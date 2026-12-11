#!/usr/bin/python3
"""Privileged sysfs writer. Peer UID restricted, leased writes, automatic reset.

GPL-2.0-only, part of the Linux port of MacBreeze (see repository NOTICE).
The service never executes arbitrary client commands or accepts client paths.
"""
import json
import math
import os
import signal
import socket
import struct
import time
from pathlib import Path

def read(p): return Path(p).read_text().strip()

class Controller:
    def __init__(self, root='/sys/class/hwmon', clock=time.monotonic):
        self.root=Path(root); self.clock=clock; self.leases={}; self.last_error=''; self.shutdown_since=None
        self.guard_temp=90; self.shutdown={}
        self.policy_deadline=0
    def fans(self):
        fans={}
        for p in self.root.glob('hwmon*'):
            if read(p/'name')!='macsmc_hwmon': continue
            for f in p.glob('fan*_target'):
                stem=f.name[:-7]
                fans[int(stem[3:])]=(f,int(read(p/(stem+'_min'))),int(read(p/(stem+'_max'))))
        return fans
    def hottest(self):
        values=[]
        for p in self.root.glob('hwmon*'):
            if read(p/'name') not in ('coretemp','macsmc_hwmon','amdgpu'): continue
            for f in p.glob('temp*_input'):
                try:
                    t=float(read(f))/1000
                    if math.isfinite(t) and 0<t<130: values.append(t)
                except (OSError,ValueError): pass
        return max(values) if values else None
    def write(self,index,rpm):
        path,lo,hi=self.fans()[index]
        if type(rpm) is not int or (rpm!=0 and not lo<=rpm<=hi):
            raise ValueError(f'RPM außerhalb der Hardwaregrenzen {lo}–{hi}')
        path.write_text(str(rpm))
    def reset(self,index):
        self.write(index,0); self.leases.pop(index,None)
    def reset_all(self):
        for index in self.fans():
            try: self.reset(index)
            except OSError as e: self.last_error=str(e)
    def handle(self,obj):
        cmd=obj.get('command','status')
        if cmd=='set':
            items=obj.get('fans')
            if not isinstance(items,list) or len(items)>8: raise ValueError('Ungültige Lüfterliste')
            fans=self.fans()
            # Validate the complete transaction before touching hardware.
            for item in items:
                i=item.get('index'); rpm=item.get('rpm')
                if type(i) is not int or i not in fans or type(rpm) is not int: raise ValueError('Ungültiger Lüfter')
                _,lo,hi=fans[i]
                if rpm!=0 and not lo<=rpm<=hi: raise ValueError('Ungültige Drehzahl')
            guard=obj.get('guard_temp',90)
            if not isinstance(guard,(int,float)) or not math.isfinite(guard) or not 60<=guard<=100: raise ValueError('Ungültige Temperaturgrenze')
            shutdown=obj.get('shutdown',{})
            if not isinstance(shutdown,dict): raise ValueError('Ungültige Abschaltregel')
            if shutdown:
                temp=shutdown.get('temperature',100); delay=shutdown.get('delay',10); stall=shutdown.get('stall',0)
                if not all(type(v) in (int,float) and math.isfinite(v) for v in (temp,delay,stall)) or not 70<=temp<=110 or not 5<=delay<=120 or not 0<=stall<=3000: raise ValueError('Ungültige Abschaltregel')
            self.guard_temp=guard; self.shutdown=shutdown; self.policy_deadline=self.clock()+10
            try:
                hottest=self.hottest()
                for item in items:
                    i,rpm=item['index'],item['rpm']
                    if rpm and hottest is None: raise RuntimeError('Kein gültiger Temperatursensor; Automatik bleibt aktiv')
                    actual=fans[i][2] if rpm and hottest>=self.guard_temp else rpm
                    self.write(i,actual)
                    if rpm: self.leases[i]=(self.clock()+10,rpm)
                    else: self.leases.pop(i,None)
            except Exception:
                self.reset_all(); raise
        elif cmd=='auto':
            self.reset_all(); self.shutdown={}
        elif cmd!='status':
            raise ValueError('Unbekannter Befehl')
        return dict(ok=True,manual=sorted(self.leases),temperature=self.hottest(),error=self.last_error)
    def tick(self):
        hottest=self.hottest()
        for i,(expires,rpm) in list(self.leases.items()):
            try:
                if self.clock()>expires or hottest is None:
                    self.reset(i)
                else:
                    self.write(i,self.fans()[i][2] if hottest>=self.guard_temp else rpm)
            except (OSError,ValueError,KeyError) as e:
                self.last_error=str(e)
                try: self.reset(i)
                except OSError: pass
        if self.clock()>self.policy_deadline:
            self.shutdown={}; self.shutdown_since=None
        if self.shutdown:
            over=hottest is not None and hottest>=self.shutdown.get('temperature',100)
            stall=self.shutdown.get('stall',0)
            stuck=False
            for i in self.leases:
                path,_,_=self.fans()[i]
                actual=int(read(path.with_name(f'fan{i}_input')))
                stuck |= bool(stall and actual<stall)
            if over or stuck:
                if self.shutdown_since is None: self.shutdown_since=self.clock()
                if self.clock()-self.shutdown_since>=self.shutdown.get('delay',10):
                    self.reset_all()
                    import subprocess
                    subprocess.run(['/usr/bin/systemctl','poweroff'],check=True,timeout=10)
                    self.shutdown={}
            else: self.shutdown_since=None

def main():
    if os.geteuid()!=0: raise SystemExit('Der Hardwaredienst muss als root laufen.')
    uid=int(os.environ['MACBREEZE_UID'])
    c=Controller()
    param=Path('/sys/module/macsmc_hwmon/parameters/fan_control')
    if param.exists(): param.write_text('1')
    directory=Path('/run/macbreeze'); directory.mkdir(mode=0o755,exist_ok=True)
    path=directory/'control.sock'; path.unlink(missing_ok=True)
    server=socket.socket(socket.AF_UNIX); server.bind(str(path)); path.chmod(0o666); server.listen(4); server.settimeout(.5)
    def stop(*_): raise KeyboardInterrupt
    signal.signal(signal.SIGTERM,stop); signal.signal(signal.SIGINT,stop)
    try:
        c.reset_all()
        while True:
            c.tick()
            try: client,_=server.accept()
            except socket.timeout: continue
            with client:
                client.settimeout(.8)
                try:
                    _,peer_uid,_=struct.unpack('3i',client.getsockopt(socket.SOL_SOCKET,socket.SO_PEERCRED,12))
                    if peer_uid not in (0,uid): raise PermissionError('Benutzer nicht freigegeben')
                    buf=b''
                    while b'\n' not in buf:
                        chunk=client.recv(4096)
                        if not chunk or len(buf)+len(chunk)>16384: raise ValueError('Ungültige Anfrage')
                        buf+=chunk
                    reply=c.handle(json.loads(buf.split(b'\n')[0]))
                except Exception as e: reply=dict(ok=False,error=str(e))
                try: client.sendall(json.dumps(reply).encode()+b'\n')
                except OSError: pass
    except KeyboardInterrupt: pass
    finally:
        c.reset_all(); server.close(); path.unlink(missing_ok=True)

if __name__=='__main__': main()
