#!/usr/bin/python3
# MacBreeze Linux: GPL-2.0-only. See repository NOTICE and LICENSE.
import argparse
from collections import deque
import copy
import csv
import datetime
import json
import math
import os
import re
import sys
import time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'MacTools-Ubuntu'))
from common import Config, Hardware, SystemStats, LANGUAGES, ROOT, autostart, curve_rpm, fan_request, setup_hardware
import gi
gi.require_version('Gtk','3.0')
from gi.repository import Gtk, Gdk, GLib, Gio
import cairo

THEMES = {
    'studio': ('Studio', '#F1F5F5', '#FFFFFF', '#18353B', '#526C74', '#11776F'),
    'cockpit': ('Cockpit', '#121A1C', '#1C282B', '#F1F4ED', '#A5B7B5', '#BC7133'),
    'focus': ('Fokus', '#F7F6FB', '#FFFFFF', '#302D46', '#6A667C', '#6257AA'),
    'modern': ('Modern', '#0D1220', '#161E30', '#EAF2FF', '#8A9BB8', '#1EC8E8'),
    'gaming': ('Gaming / RGB', '#07070B', '#101018', '#F4F4FF', '#8C8CA8', '#FF2BD6'),
    'macos': ('macOS hell', '#ECECF0', '#FFFFFF', '#1D1D1F', '#6E6E73', '#007AFF'),
    'macosdark': ('macOS dunkel', '#1E1E1E', '#2C2C2E', '#F5F5F7', '#98989D', '#0A84FF'),
    'minimal': ('Minimal', '#151515', '#1A1A1A', '#E4E4E4', '#7C7C7C', '#5B8DEF'),
}
DEFAULTS=dict(theme='studio',accent='',language='de',fahrenheit=False,nav_top=False,overlay=False,overlay_horizontal=False,tray_mode='highest',start_minimized=False,close_to_tray=True,autostart=False,smoothing=True,logging=False,guard_temp=90,shutdown=False,shutdown_temp=100,shutdown_delay=10,stall_rpm=0,fans={},profiles={},startup_profile='',sensor_names={},width=1120,height=800)

class Curve(Gtk.DrawingArea):
    def __init__(self,minimum,maximum,points,changed):
        super().__init__(); self.lo=minimum; self.hi=maximum; self.points=copy.deepcopy(points); self.changed=changed; self.drag=-1
        self.set_size_request(280,155); self.add_events(Gdk.EventMask.BUTTON_PRESS_MASK|Gdk.EventMask.BUTTON_RELEASE_MASK|Gdk.EventMask.POINTER_MOTION_MASK)
        self.connect('draw',self.draw); self.connect('button-press-event',self.press); self.connect('button-release-event',self.release); self.connect('motion-notify-event',self.move)
        self.live=None
    def xy(self,t,r):
        return (34+(t-20)/90*(self.get_allocated_width()-48),self.get_allocated_height()-24-(r-self.lo)/max(1,self.hi-self.lo)*(self.get_allocated_height()-38))
    def inverse(self,x,y):
        t=max(20,min(110,20+(x-34)/max(1,self.get_allocated_width()-48)*90))
        r=max(self.lo,min(self.hi,self.lo+(self.get_allocated_height()-24-y)/max(1,self.get_allocated_height()-38)*(self.hi-self.lo)))
        return [round(t,1),round(r)]
    def draw(self,w,c):
        c.set_line_width(1); c.set_font_size(10)
        for t in (20,40,60,80,100,110):
            x,_=self.xy(t,self.lo); c.set_source_rgba(.5,.6,.7,.2); c.move_to(x,12); c.line_to(x,self.get_allocated_height()-24); c.stroke()
            c.set_source_rgba(.55,.65,.78,1); c.move_to(x-7,self.get_allocated_height()-7); c.show_text(str(t)+'°')
        for r in (self.lo,(self.lo+self.hi)/2,self.hi):
            _,y=self.xy(20,r); c.set_source_rgba(.5,.6,.7,.2); c.move_to(34,y); c.line_to(self.get_allocated_width()-14,y); c.stroke()
            c.set_source_rgba(.55,.65,.78,1); c.move_to(0,y); c.show_text(str(round(r)))
        c.set_source_rgb(.35,.65,1); c.set_line_width(2.5)
        for i,(t,r) in enumerate(self.points):
            x,y=self.xy(t,r)
            if i==0: c.move_to(x,y)
            else: c.line_to(x,y)
        c.stroke()
        for t,r in self.points:
            x,y=self.xy(t,r); c.arc(x,y,5,0,math.tau); c.fill()
        if self.live:
            x,y=self.xy(*self.live); c.set_source_rgb(1,.4,.3); c.arc(x,y,4,0,math.tau); c.fill()
        return False
    def press(self,w,e):
        nearest=min(range(len(self.points)),key=lambda i:math.dist(self.xy(*self.points[i]),(e.x,e.y)))
        close=math.dist(self.xy(*self.points[nearest]),(e.x,e.y))<14
        if e.button==3 and close and len(self.points)>2:
            self.points.pop(nearest); self.changed(); self.queue_draw()
        elif e.button==1 and e.type==Gdk.EventType._2BUTTON_PRESS and not close:
            p=self.inverse(e.x,e.y)
            if all(abs(t-p[0])>=1 for t,r in self.points):
                self.points.append(p); self.points.sort(); self.changed(); self.queue_draw()
        elif e.button==1 and close: self.drag=nearest
    def move(self,w,e):
        if self.drag<0: return
        p=self.inverse(e.x,e.y); i=self.drag
        p[0]=max(self.points[i-1][0]+1 if i else 20,min(self.points[i+1][0]-1 if i+1<len(self.points) else 110,p[0]))
        self.points[i]=p; self.queue_draw()
    def release(self,*_):
        if self.drag>=0: self.drag=-1; self.changed()

class History(Gtk.DrawingArea):
    def __init__(self, app):
        super().__init__()
        self.app=app
        self.set_size_request(200,165)
        self.connect('draw',self.draw)

    def draw(self, widget, cr):
        width,height=self.get_allocated_width(),self.get_allocated_height()
        cr.set_source_rgba(.45,.55,.57,.18)
        for part in (1,2,3):
            y=int(part*height/4)+.5
            cr.move_to(0,y); cr.line_to(width,y)
        cr.set_line_width(1); cr.stroke()
        if len(self.app.history)<2:return False
        end=self.app.history[-1][0]
        for index,color in [(1,self.app.accent),(2,THEMES[self.app.s['theme']][4])]:
            first=True
            for sample in self.app.history:
                if sample[0]<end-300 or sample[index] is None:continue
                x=width*(1-(end-sample[0])/300)
                y=(height-4)*(1-max(0,min(1,sample[index])))+2
                if first:cr.move_to(x,y); first=False
                else:cr.line_to(x,y)
            rgba=Gdk.RGBA(); rgba.parse(color)
            cr.set_source_rgb(rgba.red,rgba.green,rgba.blue); cr.set_line_width(2); cr.stroke()
        return False


class ModeSelector(Gtk.Box):
    def __init__(self, choices, selected, changed):
        super().__init__(orientation=Gtk.Orientation.HORIZONTAL,spacing=2)
        self.set_halign(Gtk.Align.START)
        self.get_style_context().add_class('segments')
        self.buttons={}
        self.selected=selected
        self.changed=changed
        for key,text in choices:
            button=Gtk.Button(label=text)
            button.connect('clicked',lambda _,k=key:self.choose(k))
            self.buttons[key]=button
            self.pack_start(button,False,False,0)
        self.set_active_id(selected)

    def get_active_id(self):return self.selected

    def set_active_id(self,key):
        self.selected=key
        for name,button in self.buttons.items():
            context=button.get_style_context()
            if key==name:context.add_class('selected')
            else:context.remove_class('selected')
        if hasattr(self,'update'):self.update()

    def choose(self,key):
        self.set_active_id(key)
        self.changed(key)


class App(Gtk.Application):
    def __init__(self,args):
        super().__init__(application_id='org.garagelab.MacBreezeLinux',flags=Gio.ApplicationFlags.NON_UNIQUE if args.smoke_test else Gio.ApplicationFlags.FLAGS_NONE)
        self.args=args; self.cfg=Config('macbreeze-linux',DEFAULTS); self.s=self.cfg.data
        if getattr(args,'theme',None): self.s['theme']=args.theme
        self.hw=Hardware(); self.sys=SystemStats(); self.history=deque(maxlen=301); self.values={}; self.active={}; self.controls={}; self.sensor_store=None; self.logger=None; self.logfile=None; self.indicator=None; self.overlay=None; self.error=''; self.last_guard=None; self.last_save=time.monotonic()
        self.trans={}; self.load_language()
        self.connect('activate',self.activate); self.connect('shutdown',self.cleanup)
    def load_language(self):
        path=ROOT/'translations'/'macbreeze'/f"{self.s['language']}.json"
        self.trans=json.loads(path.read_text()) if path.exists() else {}
        de=ROOT/'translations'/'macbreeze'/'de.json'; self.reverse={v:k for k,v in json.loads(de.read_text()).items()} if de.exists() else {}
    def t(self,s): return self.trans.get(self.reverse.get(s,s),s).replace('Windows','Ubuntu')
    def save(self):
        if self.args.smoke_test:return
        try: self.cfg.save()
        except Exception as e: self.error=str(e)
    def box(self,spacing=12,vertical=True): return Gtk.Box(orientation=Gtk.Orientation.VERTICAL if vertical else Gtk.Orientation.HORIZONTAL,spacing=spacing)
    def label(self,text='',css=None):
        w=Gtk.Label(label=self.t(text),xalign=0); w.set_line_wrap(True)
        if css: w.get_style_context().add_class(css)
        return w
    def button(self,text,fn):
        b=Gtk.Button(label=self.t(text)); b.connect('clicked',lambda *_:fn()); return b
    def apply_theme(self):
        _,bg,card,text,sub,accent=THEMES.get(self.s['theme'],THEMES['studio'])
        self.accent=self.s['accent'] or accent
        if not re.fullmatch(r'#[0-9a-fA-F]{6}',self.accent): self.accent=accent
        css=f'''window, .background {{background:{bg};color:{text};font-family:Sans;}}
        label {{color:{text};}} .muted {{color:{sub};font-size:11px;}} .title {{font-size:27px;font-weight:bold;}}
        .hero {{font-size:32px;font-weight:bold;}} .card {{background:{card};border-radius:{'2' if self.s['theme']=='minimal' else '14'}px;padding:18px;border:1px solid alpha({sub},0.18);}}
        button {{padding:9px 13px;border-radius:8px;box-shadow:none;text-shadow:none;background:{card};color:{text};border:1px solid alpha({sub},0.3);}}
        button:checked,button.suggested-action,button.selected {{background:{self.accent};color:white;}}
        .segments {{background:alpha({sub},0.07);border:1px solid alpha({sub},0.22);border-radius:12px;padding:3px;}}
        .segments button {{border:0;min-width:55px;padding:6px 12px;background:transparent;}}
        .segments button.selected, .segments button.selected label {{background:{self.accent};color:white;}}
        .rpm {{font-size:38px;font-weight:bold;}} .chrome {{background:{card};padding:8px 14px;}}
        progressbar trough {{min-height:8px;background:alpha({sub},0.15);border:0;border-radius:4px;}}
        progressbar progress {{min-height:8px;border:0;border-radius:4px;}}
        stacksidebar row {{padding:14px 10px;border-radius:12px;}} stacksidebar row:selected {{background:{self.accent};}}
        stacksidebar row:selected label {{color:white;}}
        entry,spinbutton,combobox button,textview,textview text,treeview {{background:{card};color:{text};}}
        notebook header,headerbar,stacksidebar {{background:{card};color:{text};}} progressbar progress,scale highlight {{background:{self.accent};}}
        tooltip {{background:{card};color:{text};}}'''
        if hasattr(self,'css'): Gtk.StyleContext.remove_provider_for_screen(Gdk.Screen.get_default(),self.css)
        self.css=Gtk.CssProvider(); self.css.load_from_data(css.encode())
        Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(),self.css,Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
    def activate(self,*_):
        if hasattr(self,'window'): self.window.present(); return
        self.window=Gtk.ApplicationWindow(application=self,title='MacBreeze'); self.window.set_default_size(self.s['width'],self.s['height']); self.window.set_skip_taskbar_hint(True); self.window.connect('delete-event',self.on_close)
        bar=Gtk.HeaderBar(); bar.set_show_close_button(True); bar.set_custom_title(Gtk.Label(label=''))
        self.window.set_titlebar(bar)
        head=self.box(10,False); bar.pack_start(head)
        icon=Gtk.Image()
        from gi.repository import GdkPixbuf
        icon.set_from_pixbuf(GdkPixbuf.Pixbuf.new_from_file_at_scale(str(Path(__file__).with_name('macbreeze.png')),18,18,True))
        head.pack_start(icon,False,False,0)
        head.pack_start(self.label('MacBreeze'),False,False,0); head.pack_start(self.label('v2.1','muted'),False,False,0)
        self.title_stats=self.label('','muted'); head.pack_start(self.title_stats,False,False,0)
        self.apply_theme(); self.build()
        if not self.args.smoke_test:self.setup_tray()
        self.window.show_all()
        if (self.s['start_minimized'] or getattr(self.args,'tray',False)) and self.indicator and not self.args.smoke_test: self.window.hide()
        self.tick(); GLib.timeout_add(1000,self.tick)
        if self.s['startup_profile'] in self.s['profiles'] and not self.args.smoke_test: self.load_profile(self.s['startup_profile'])
        elif not self.args.smoke_test and Path('/run/macbreeze/control.sock').exists():
            # Match the original application's "restore last state" behavior.
            saved=copy.deepcopy(self.s['fans'])
            for i,cfg in saved.items():
                if i in self.controls and cfg['mode']!='auto': self.apply_fan(i)
        if self.cfg.error: self.error='Einstellungsdatei fehlerhaft: '+self.cfg.error
        if self.args.smoke_test: GLib.timeout_add(1400,self.smoke_done)
    def build(self):
        old=self.window.get_child()
        if old: self.window.remove(old)
        outer=self.box(0); self.window.add(outer)
        self.badge=self.label('','muted')
        top=self.s['theme'] in ('cockpit','focus') or (self.s['theme']!='studio' and self.s['nav_top'])
        content=self.box(0,vertical=top); outer.pack_start(content,True,True,0)
        self.stack=Gtk.Stack(transition_type=Gtk.StackTransitionType.CROSSFADE); self.stack.set_transition_duration(160); self.stack.set_border_width(14)
        if top:
            nav=Gtk.StackSwitcher(stack=self.stack); nav.set_halign(Gtk.Align.CENTER)
        else: nav=Gtk.StackSidebar(stack=self.stack); nav.set_size_request(165,-1)
        content.pack_start(nav,False,False,0); content.pack_start(self.stack,True,True,0)
        self.controls={}
        self.stack.add_titled(self.fans_page(),'fans',self.t('Fans')); self.stack.add_titled(self.sensors_page(),'sensors',self.t('Sensors')); self.stack.add_titled(self.system_page(),'system',self.t('System')); self.stack.add_titled(self.profiles_page(),'profiles',self.t('Profiles')); self.stack.add_titled(self.settings_page(),'settings',self.t('Settings'))
        footer=self.box(10,False); footer.get_style_context().add_class('chrome'); outer.pack_end(footer,False,False,0)
        footer.pack_start(self.badge,False,False,0); self.status=self.label('','muted'); footer.pack_start(self.status,True,True,0)
    def scrolled(self,w):
        s=Gtk.ScrolledWindow(); s.set_policy(Gtk.PolicyType.AUTOMATIC,Gtk.PolicyType.AUTOMATIC); s.add(w); return s
    def fans_page(self):
        page=self.box(12)
        if self.s['theme'] in ('studio','focus','cockpit'):
            page.pack_start(self.label('MACBREEZE / '+THEMES[self.s['theme']][0].upper(),'muted'),False,False,0)
        page.pack_start(self.label(self.t('Fans'),'title'),False,False,0)
        self.summary=self.label('')
        body=self.box(14,False)
        column=self.box(14)
        body.pack_start(column,True,True,0)
        for fan in self.hw.fans():column.pack_start(self.fan_card(fan),False,False,0)
        if not self.hw.fans():column.pack_start(self.label('Kein kompatibler SMC-Lüfter gefunden.'),False,False,0)
        chart=self.box(8); chart.get_style_context().add_class('card')
        chart.pack_start(self.label('Letzte 5 Minuten'.upper(),'muted'),False,False,0)
        self.plot=History(self); chart.pack_start(self.plot,True,True,0)
        self.history_legend=self.label('','muted'); chart.pack_start(self.history_legend,False,False,0)
        column.pack_start(chart,False,False,0)
        readings=self.box(6); readings.set_valign(Gtk.Align.START); readings.set_size_request(220,-1)
        readings.get_style_context().add_class('card'); readings.pack_start(self.label('Live-Temperaturen'.upper(),'muted'),False,False,0)
        self.live_temps={}
        sensors=self.hw.sensors()
        for group, wanted in [('CPU',[('TCXC','CPU (PECI)'),('TC0P','CPU (Umgebung)')]),('GPU',[('TGDD','GPU (Die)'),('TG0P','GPU (Umgebung)')]),('System',[('TM0P','Speicher'),('TB0T','Akku'),('TW0P','WLAN')])]:
            rows=[]
            for key,caption in wanted:
                sensor=next((v for v in sensors if v['label'].endswith('('+key+')')),None)
                if sensor:rows.append((sensor,caption))
            if rows:readings.pack_start(self.label(group,'muted'),False,False,0)
            for sensor,caption in rows:
                line=self.box(4,False); line.pack_start(self.label(caption),True,True,0)
                value=self.label('—'); line.pack_end(value,False,False,0); self.live_temps[sensor['key']]=value
                readings.pack_start(line,False,False,0)
        body.pack_start(readings,False,False,0)
        scroll=self.scrolled(body)
        scroll.set_policy(Gtk.PolicyType.NEVER,Gtk.PolicyType.AUTOMATIC)
        def resize(_,allocation):
            orientation=Gtk.Orientation.VERTICAL if allocation.width<780 else Gtk.Orientation.HORIZONTAL
            if body.get_orientation()!=orientation:body.set_orientation(orientation)
        scroll.connect('size-allocate',resize)
        page.pack_start(scroll,True,True,0)
        return page

    def fan_card(self,fan):
        i=str(fan['index']); cfg=self.s['fans'].setdefault(i,dict(mode='auto',rpm=round(fan['minimum']),sensor='highest',points=[[35,fan['minimum']],[60,fan['minimum']],[80,(fan['minimum']+fan['maximum'])/2],[95,fan['maximum']]]))
        card=self.box(8); card.get_style_context().add_class('card')
        head=self.box(4,False); name=self.box(2)
        label=fan['label']
        name.pack_start(self.label(f"LÜFTER {fan['index']-1} · {label.upper()}",'muted'),False,False,0)
        name.pack_start(self.label(f"Bereich {fan['minimum']:.0f}–{fan['maximum']:.0f} RPM",'muted'),False,False,0)
        head.pack_start(name,True,True,0)
        actual=self.label('—','rpm'); head.pack_start(actual,False,False,0); head.pack_start(self.label('RPM','muted'),False,False,0)
        controls=self.box(8)
        shell=self.box(14,self.s['theme'] not in ('focus','cockpit'))
        if self.s['theme'] in ('focus','cockpit'):
            head.set_orientation(Gtk.Orientation.VERTICAL); head.set_halign(Gtk.Align.START)
        shell.pack_start(head,False,False,0); shell.pack_start(controls,True,True,0); card.pack_start(shell,True,True,0)
        gauge=Gtk.ProgressBar(); controls.pack_start(gauge,False,False,0)
        live=self.label('','muted'); controls.pack_start(live,False,False,0)
        def choose(key):
            if key in ('auto','max') and not self.args.smoke_test:self.apply_fan(i)
        mode=ModeSelector([('auto','Auto'),('max','Max'),('fixed',self.t('Manual')),('curve',self.t('Curve'))],cfg['mode'],choose)
        controls.pack_start(mode,False,False,0)
        rpm=Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL,fan['minimum'],fan['maximum'],10)
        rpm.set_digits(0); rpm.set_value(max(fan['minimum'],min(fan['maximum'],cfg['rpm']))); controls.pack_start(rpm,False,False,0)
        sensor=Gtk.ComboBoxText(); sensor.append('highest','Höchste Temperatur')
        for item in self.hw.sensors():
            if item['kind']=='temp':sensor.append(item['key'],self.s['sensor_names'].get(item['key'],item['label']))
        from gi.repository import Pango
        for cell in sensor.get_cells():
            cell.set_property('ellipsize',Pango.EllipsizeMode.END); cell.set_property('max-width-chars',36)
        sensor.set_active_id(cfg['sensor']); controls.pack_start(sensor,False,False,0)
        curve=Curve(fan['minimum'],fan['maximum'],cfg['points'],lambda:self.curve_changed(i)); controls.pack_start(curve,False,False,0)
        note=self.label('Punkt ziehen · Doppelklick ergänzt · Rechtsklick entfernt','muted'); controls.pack_start(note,False,False,0)
        row=self.box(6,False); apply=self.button('Anwenden',lambda:self.apply_fan(i))
        apply.get_style_context().add_class('suggested-action'); row.pack_start(apply,False,False,0); apply.show_all()
        copy_btn=self.button('Kurve für alle',lambda:self.copy_curve(i)); row.pack_start(copy_btn,False,False,0); controls.pack_start(row,False,False,0)
        self.controls[i]=dict(fan=fan,gauge=gauge,actual=actual,live=live,mode=mode,rpm=rpm,sensor=sensor,curve=curve)
        for child in (rpm,sensor,curve,note,row,copy_btn):child.set_no_show_all(True)
        def update():
            key=mode.get_active_id()
            rpm.set_visible(key=='fixed')
            for widget in (sensor,curve,note,copy_btn):widget.set_visible(key=='curve')
            row.set_visible(key in ('curve','fixed'))
            apply.set_label('Kurve anwenden' if key=='curve' else 'RPM anwenden')
        mode.update=update; update()
        return card
    def curve_changed(self,i):
        if i in self.active and self.active[i]['mode']=='curve': self.apply_fan(i)
    def read_fan(self,i):
        w=self.controls[i]
        return dict(mode=w['mode'].get_active_id(),rpm=round(w['rpm'].get_value()),sensor=w['sensor'].get_active_id() or 'highest',points=copy.deepcopy(w['curve'].points))
    def apply_fan(self,i):
        cfg=self.read_fan(i)
        try:
            desired=self.rpm_for(i,cfg)
            fan_request(dict(command='set',fans=[dict(index=int(i),rpm=desired)],guard_temp=self.s['guard_temp'],shutdown=self.shutdown_rule()))
            self.active[i]=cfg; self.s['fans'][i]=copy.deepcopy(cfg); self.error=''; self.save()
        except Exception as e: self.error=str(e)+' · Hardware einrichten, falls der Dienst fehlt.'
    def copy_curve(self,i):
        source=self.controls[i]
        for j,w in self.controls.items():
            if j==i: continue
            w['curve'].points=[[t,max(w['fan']['minimum'],min(w['fan']['maximum'],r))] for t,r in source['curve'].points]; w['curve'].queue_draw(); w['sensor'].set_active_id(source['sensor'].get_active_id())
    def rpm_for(self,i,cfg):
        fan=self.controls[i]['fan']
        if cfg['mode']=='auto': return 0
        if cfg['mode']=='max': return round(fan['maximum'])
        if cfg['mode']=='fixed': return max(round(fan['minimum']),min(round(fan['maximum']),round(cfg['rpm'])))
        temp=max((v for k,v in self.values.items() if k in self.tempkeys and 0<v<130),default=None) if cfg['sensor']=='highest' else self.values.get(cfg['sensor'])
        if temp is None: raise RuntimeError('Kurvensensor nicht verfügbar; Automatik wird verwendet')
        rpm=curve_rpm(temp,cfg['points'],fan['minimum'],fan['maximum'])
        self.controls[i]['curve'].live=(temp,rpm); self.controls[i]['curve'].queue_draw()
        return rpm
    def shutdown_rule(self):
        return dict(temperature=self.s['shutdown_temp'],delay=self.s['shutdown_delay'],stall=self.s['stall_rpm']) if self.s['shutdown'] else {}
    def auto_all(self):
        try:
            fan_request(dict(command='auto')); self.active.clear(); self.error='';
            for index,w in self.controls.items():
                w['mode'].set_active_id('auto')
                self.s['fans'][index]['mode']='auto'
            self.save()
        except Exception as e: self.error=str(e)
    def sensors_page(self):
        page=self.box(); search=Gtk.SearchEntry(); search.set_placeholder_text('Sensorname, Gruppe oder Rohkennung suchen'); page.pack_start(search,False,False,0)
        self.sensor_store=Gtk.ListStore(str,str,str,str,str)
        filt=self.sensor_store.filter_new(); filt.set_visible_func(lambda model,it,data: search.get_text().lower() in ' '.join(model[it]).lower())
        search.connect('search-changed',lambda *_:filt.refilter())
        tree=Gtk.TreeView(model=filt); tree.set_headers_visible(True)
        for n,title in enumerate(['Gruppe','Sensor / eigener Name','Wert','Rohkennung']):
            renderer=Gtk.CellRendererText()
            if n==1:
                renderer.set_property('editable',True)
                def edit(r,path,value):
                    key=filt[path][4]; self.s['sensor_names'][key]=value.strip(); self.save()
                renderer.connect('edited',edit)
            col=Gtk.TreeViewColumn(title,renderer,text=n); col.set_resizable(True); col.set_expand(n==1); tree.append_column(col)
        page.pack_start(self.scrolled(tree),True,True,0); page.pack_start(self.label('Namen per Doppelklick bearbeiten. Rohkennungen entsprechen den vom Linux-Treiber veröffentlichten Sensoren.','muted'),False,False,0); return page
    def system_page(self):
        page=self.box(); self.system_label=self.label('','hero'); page.pack_start(self.system_label,False,False,0)
        self.details=self.label(''); page.pack_start(self.details,False,False,0)
        page.pack_start(self.label('Prozesse mit hoher CPU-Last','title'),False,False,0)
        self.process_store=Gtk.ListStore(str,str,str,str); tree=Gtk.TreeView(model=self.process_store)
        for n,title in enumerate(['CPU','PID','Prozess','RAM']): tree.append_column(Gtk.TreeViewColumn(title,Gtk.CellRendererText(),text=n))
        page.pack_start(self.scrolled(tree),True,True,0); return page
    def profiles_page(self):
        page=self.box(); page.pack_start(self.label(self.t('Profiles'),'title'),False,False,0)
        self.profile_box=Gtk.ComboBoxText(); self.refresh_profiles(); page.pack_start(self.profile_box,False,False,0)
        row=self.box(vertical=False)
        row.pack_start(self.button('Anwenden',lambda:self.load_profile(self.profile_box.get_active_text())),False,False,0)
        row.pack_start(self.button('Löschen',self.delete_profile),False,False,0)
        row.pack_start(self.button('Als Startprofil',self.start_profile),False,False,0); page.pack_start(row,False,False,0)
        self.profile_name=Gtk.Entry(); self.profile_name.set_placeholder_text('Name des neuen Profils'); page.pack_start(self.profile_name,False,False,0); page.pack_start(self.button('Aktuelle Einstellungen speichern',self.store_profile),False,False,0)
        page.pack_start(self.label('Profile speichern Modus, Drehzahl, Sensor und Kurve pro Lüfter. Das Startprofil wird erst nach dem nächsten Programmstart angewendet.','muted'),False,False,0)
        page.pack_start(self.button('Startprofil deaktivieren',lambda:self.set_value('startup_profile','')),False,False,0); return page
    def refresh_profiles(self):
        self.profile_box.remove_all()
        for name in sorted(self.s['profiles']): self.profile_box.append_text(name)
        self.profile_box.set_active(0)
    def store_profile(self):
        name=self.profile_name.get_text().strip()
        if not name: return
        self.s['profiles'][name]={i:self.read_fan(i) for i in self.controls}; self.save(); self.refresh_profiles(); self.update_tray_menu()
    def delete_profile(self):
        name=self.profile_box.get_active_text(); self.s['profiles'].pop(name,None)
        if self.s['startup_profile']==name: self.s['startup_profile']=''
        self.save(); self.refresh_profiles(); self.update_tray_menu()
    def start_profile(self): self.set_value('startup_profile',self.profile_box.get_active_text() or '')
    def load_profile(self,name):
        if name not in self.s['profiles']: return
        for i,cfg in self.s['profiles'][name].items():
            if i not in self.controls: continue
            w=self.controls[i]; w['mode'].set_active_id(cfg['mode']); w['rpm'].set_value(cfg['rpm']); w['sensor'].set_active_id(cfg['sensor']); w['curve'].points=copy.deepcopy(cfg['points']); w['curve'].queue_draw()
        try:
            selected={i:copy.deepcopy(cfg) for i,cfg in self.s['profiles'][name].items() if i in self.controls}
            fans=[dict(index=int(i),rpm=self.rpm_for(i,cfg)) for i,cfg in selected.items()]
            fan_request(dict(command='set',fans=fans,guard_temp=self.s['guard_temp'],shutdown=self.shutdown_rule()))
            self.active.update(selected); self.s['fans'].update(selected); self.error=''; self.save()
        except Exception as e: self.error=str(e)
    def set_value(self,key,value): self.s[key]=value; self.save()
    def settings_page(self):
        page=self.box(); grid=Gtk.Grid(column_spacing=16,row_spacing=12); page.pack_start(grid,False,False,0); row=0
        def combo(title,key,values,rebuild=False):
            nonlocal row
            grid.attach(self.label(title),0,row,1,1); c=Gtk.ComboBoxText()
            for k,v in values: c.append(k,v)
            from gi.repository import Pango
            for cell in c.get_cells():
                cell.set_property('ellipsize',Pango.EllipsizeMode.END); cell.set_property('max-width-chars',42)
            c.set_active_id(self.s[key]); grid.attach(c,1,row,1,1); row+=1
            def change(*_):
                self.s[key]=c.get_active_id(); self.save()
                if key=='language': self.load_language()
                if rebuild: GLib.idle_add(self.rebuild)
            c.connect('changed',change)
        combo('Look','theme',[(k,v[0]) for k,v in THEMES.items()],True)
        combo('Sprache / Language','language',list(LANGUAGES.items()),True)
        combo('Infobereich','tray_mode',[('icon','Symbol'),('highest','Höchste Temperatur'),('none','Aus')]+[(s['key'],s['label']) for s in self.hw.sensors() if s['kind']=='temp'])
        grid.attach(self.label('Akzentfarbe'),0,row,1,1); color=Gtk.ColorButton(); rgba=Gdk.RGBA(); rgba.parse(self.accent); color.set_rgba(rgba)
        def choose(*_):
            r=color.get_rgba(); self.s['accent']='#%02x%02x%02x'%tuple(round(v*255) for v in (r.red,r.green,r.blue)); self.save(); self.apply_theme()
        color.connect('color-set',choose); grid.attach(color,1,row,1,1); row+=1
        grid.attach(self.button('Designfarbe',lambda:(self.set_value('accent',''),self.apply_theme())),1,row,1,1); row+=1
        def toggle(title,key,fn=None):
            nonlocal row
            w=Gtk.CheckButton(label=title); w.set_active(self.s[key]); grid.attach(w,0,row,2,1); row+=1
            def change(*_):
                self.set_value(key,w.get_active())
                if fn: fn(w.get_active())
            w.connect('toggled',change)
        toggle('Mit Ubuntu starten','autostart',lambda enabled:autostart('macbreeze-linux',enabled))
        toggle('Minimiert starten','start_minimized'); toggle('Beim Schließen im Infobereich weiterlaufen','close_to_tray')
        toggle('Menüleiste oben','nav_top',lambda *_:GLib.idle_add(self.rebuild)); toggle('Fahrenheit','fahrenheit')
        toggle('Drehzahl sanft ändern','smoothing'); toggle('Overlay anzeigen','overlay',lambda *_:self.update_overlay()); toggle('Overlay horizontal','overlay_horizontal',lambda *_:self.update_overlay(True)); toggle('Messwerte als CSV aufzeichnen','logging')
        def spin(title,key,lo,hi):
            nonlocal row
            w=Gtk.SpinButton.new_with_range(lo,hi,1); w.set_value(self.s[key]); w.connect('value-changed',lambda *_:self.set_value(key,w.get_value_as_int())); grid.attach(self.label(title),0,row,1,1); grid.attach(w,1,row,1,1); row+=1
        spin('Notkühlung ab °C','guard_temp',60,100)
        toggle('Notabschaltung aktivieren','shutdown'); spin('Abschaltung ab °C','shutdown_temp',70,110); spin('Dauer über Grenze (Sekunden)','shutdown_delay',5,120); spin('Lüfterstillstand unter RPM (0 = aus)','stall_rpm',0,3000)
        page.pack_start(self.label('Hardwaresteuerung läuft über einen begrenzten Dienst. Bei ausbleibender Verbindung wechselt er nach spätestens 10 Sekunden zurück auf Automatik. Temperaturregeln ersetzen keine Hardware-Schutzschaltung.','muted'),False,False,0)
        page.pack_start(self.button('Protokollordner öffnen',lambda:Gio.AppInfo.launch_default_for_uri(self.cfg.dir.as_uri(),None)),False,False,0)
        page.pack_start(self.button('Hardware einrichten',self.setup),False,False,0)
        return self.scrolled(page)
    def rebuild(self):
        current=self.stack.get_visible_child_name(); self.apply_theme(); self.build(); self.window.show_all(); self.stack.set_visible_child_name(current); return False
    def setup(self):
        try: setup_hardware()
        except Exception as e: self.error=str(e)
    def format_temp(self,value): return f'{value*9/5+32:.1f} °F' if self.s['fahrenheit'] else f'{value:.1f} °C'
    def tick(self):
        try:
            sensors=self.hw.sensors(); self.values={s['key']:s['value'] for s in sensors}; self.tempkeys={s['key'] for s in sensors if s['kind']=='temp'}
            hottest=max((s['value'] for s in sensors if s['kind']=='temp' and 0<s['value']<130),default=None)
            fans=self.hw.fans(); stats=self.sys.update(); processes=self.sys.processes()
            self.summary.set_text(('Höchste Temperatur  '+self.format_temp(hottest) if hottest is not None else 'Keine Temperatur verfügbar')+'   ·   CPU '+f"{stats['cpu']:.0f}%"+'   ·   RAM '+f"{stats['memory']:.0f}%")
            self.sensor_store.clear()
            for s in sensors:
                value=self.format_temp(s['value']) if s['kind']=='temp' else f"{s['value']:.2f} {s['unit']}"
                self.sensor_store.append([s['chip'],self.s['sensor_names'].get(s['key'],s['label']),value,s['key'].split('/')[-1],s['key']])
            for f in fans:
                w=self.controls.get(str(f['index']))
                if not w: continue
                actual=f['actual']
                w['actual'].set_text('—' if actual is None else str(round(actual)))
                w['gauge'].set_fraction(max(0,min(1,(actual or 0)/max(1,f['maximum']))))
                mode=self.active.get(str(f['index']),{}).get('mode','auto')
                mode=self.s['fans'].get(str(f['index']),{}).get('mode',mode) if self.args.smoke_test else mode
                mode_label={'auto':'gesteuert vom Mac','fixed':'Manuell','curve':'Kurve','max':'Max'}.get(mode,mode)
                w['live'].set_text(f"Ziel {f['target'] or 0:.0f} RPM · {mode_label}")
            rpm=max((f['actual'] or 0 for f in fans),default=0)
            self.title_stats.set_text((self.format_temp(hottest)+'    ·    ' if hottest is not None else '')+f'{rpm:.0f} RPM')
            self.history.append((time.monotonic(),hottest/110 if hottest is not None else None,rpm/max((f['maximum'] for f in fans),default=1)))
            self.plot.queue_draw(); self.history_legend.set_text('Heißester Sensor   '+(self.format_temp(hottest) if hottest is not None else '—')+f'       Lüfter-RPM   {rpm:.0f}')
            for key,value in self.live_temps.items():
                value.set_text(self.format_temp(self.values[key]) if key in self.values else '—')
            if (self.active or self.s['shutdown']) and not self.args.smoke_test:
                try:
                    commands=[]
                    for i,cfg in self.active.items():
                        try: rpm=self.rpm_for(i,cfg)
                        except Exception: rpm=0; self.error='Kurvensensor fehlt; Automatik aktiviert.'
                        if self.s['smoothing'] and rpm and cfg['mode']=='curve':
                            actual=next((f['target'] for f in fans if f['index']==int(i)),rpm) or rpm
                            rpm=round(max(actual-300,min(actual+300,rpm)))
                        commands.append(dict(index=int(i),rpm=rpm))
                    reply=fan_request(dict(command='set',fans=commands,guard_temp=self.s['guard_temp'],shutdown=self.shutdown_rule()))
                    self.badge.set_text('●  Hardwaredienst verbunden')
                except Exception as e: self.error=str(e)
            elif Path('/run/macbreeze/control.sock').exists(): self.badge.set_text('●  Hardwaredienst bereit')
            else: self.badge.set_text('●  Lesemodus · Einrichtung fehlt')
            self.system_label.set_text(f"CPU {stats['cpu']:.0f}%     RAM {stats['memory']:.0f}%")
            battery=' · '.join(f"{b['capacity'] if b['capacity'] is not None else '—'}% {b['status']}" for b in stats['battery'])
            self.details.set_text(f"Netzwerk  ↓ {stats['down']/1024:.1f} KiB/s   ↑ {stats['up']/1024:.1f} KiB/s\nSystemlaufwerk  {stats['disk_free']/2**30:.1f} / {stats['disk_total']/2**30:.1f} GiB frei\nAkku  {battery}\nLast  {' / '.join(stats['load'])}")
            self.process_store.clear()
            for cpu,pid,name,ram in processes: self.process_store.append([f'{cpu:.1f}%',str(pid),name,f'{ram/2**20:.1f} MiB'])
            self.update_overlay(); self.log_values(sensors,fans,stats); self.update_tray(hottest)
            self.status.set_text(self.error or 'Echte Sensordaten · '+datetime.datetime.now().strftime('%H:%M:%S'))
        except Exception as e:
            self.error=str(e)
            if hasattr(self,'status'): self.status.set_text(self.error)
        return True
    def log_values(self,sensors,fans,stats):
        if not self.s['logging'] or self.args.smoke_test:
            if self.logfile: self.logfile.close(); self.logfile=None; self.logger=None
            return
        self.cfg.dir.mkdir(parents=True,exist_ok=True)
        if self.logger is None:
            path=self.cfg.dir/('measurements-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S')+'.csv'); self.logfile=path.open('w',newline=''); path.chmod(0o600); self.logger=csv.writer(self.logfile); self.logkeys=[s['key'] for s in sensors]; self.logfans=[f['index'] for f in fans]
            self.logger.writerow(['timestamp','cpu_percent','ram_percent']+self.logkeys+[f'fan{i}_rpm' for i in self.logfans])
        values={s['key']:s['value'] for s in sensors}; fv={f['index']:f['actual'] for f in fans}
        self.logger.writerow([datetime.datetime.now().astimezone().isoformat(),stats['cpu'],stats['memory']]+[values.get(k,'') for k in self.logkeys]+[fv.get(k,'') for k in self.logfans]); self.logfile.flush()
    def setup_tray(self):
        try:
            gi.require_version('AyatanaAppIndicator3','0.1'); from gi.repository import AyatanaAppIndicator3 as AI
            self.AI=AI; self.indicator=AI.Indicator.new('macbreeze-linux',str(Path(__file__).with_name('macbreeze.png')),AI.IndicatorCategory.HARDWARE); self.indicator.set_title('MacBreeze')
            self.update_tray_menu()
            self.indicator.set_status(AI.IndicatorStatus.ACTIVE)
        except (ValueError,ImportError): self.indicator=None

    def update_tray_menu(self):
        if not self.indicator:return
        menu=Gtk.Menu()
        def add(text,fn,parent=menu):
            item=Gtk.MenuItem(label=text); item.connect('activate',lambda _:fn()); parent.append(item)
        add('MacBreeze öffnen',lambda:self.window.present())
        submenu=Gtk.Menu(); item=Gtk.MenuItem(label=self.t('Profiles')); item.set_submenu(submenu); menu.append(item)
        for name in sorted(self.s['profiles']):add(name,lambda name=name:self.load_profile(name),submenu)
        if not self.s['profiles']:item.set_sensitive(False)
        def overlay():
            self.set_value('overlay',not self.s['overlay']); self.update_overlay()
        add('Overlay umschalten',overlay)
        add('Fenster verbergen',lambda:self.window.hide())
        add('Alle Lüfter auf Auto',self.auto_all)
        add('Beenden',self.quit)
        menu.show_all(); self.indicator.set_menu(menu); self.tray_menu=menu

    def update_tray(self,hottest):
        if not self.indicator: return
        mode=self.s['tray_mode']; self.indicator.set_status(self.AI.IndicatorStatus.PASSIVE if mode=='none' else self.AI.IndicatorStatus.ACTIVE)
        value=hottest if mode=='highest' else self.values.get(mode)
        self.indicator.set_label(self.format_temp(value) if value is not None and mode!='icon' else '', '')
    def update_overlay(self,rebuild=False):
        if rebuild and self.overlay: self.overlay.destroy(); self.overlay=None
        if not self.s['overlay']:
            if self.overlay: self.overlay.hide()
            return
        if self.overlay is None:
            self.overlay=Gtk.Window(title='MacBreeze Overlay',type=Gtk.WindowType.TOPLEVEL); self.overlay.set_keep_above(True); self.overlay.set_decorated(False); self.overlay.set_skip_taskbar_hint(True); self.overlay.set_accept_focus(False); self.overlay_label=Gtk.Label(); self.overlay_label.set_margin_start(15); self.overlay_label.set_margin_end(15); self.overlay_label.set_margin_top(10); self.overlay_label.set_margin_bottom(10); self.overlay.add(self.overlay_label)
        text=self.summary.get_text(); self.overlay_label.set_text(text if self.s['overlay_horizontal'] else text.replace('   ·   ','\n')); self.overlay.show_all()
    def on_close(self,*_):
        width,height=self.window.get_size(); self.s['width']=width; self.s['height']=height; self.save()
        if self.s['close_to_tray'] and self.indicator: self.window.hide(); return True
        self.quit(); return True
    def smoke_done(self):
        if self.args.screenshot:
            while Gtk.events_pending(): Gtk.main_iteration_do(False)
            surface=cairo.ImageSurface(cairo.FORMAT_ARGB32,self.window.get_allocated_width(),self.window.get_allocated_height()); self.window.draw(cairo.Context(surface)); surface.write_to_png(self.args.screenshot)
        print(json.dumps(dict(app='MacBreeze',sensors=len(self.hw.sensors()),fans=len(self.hw.fans()),themes=list(THEMES),error=self.error),ensure_ascii=False),flush=True); self.quit(); return False
    def cleanup(self,*_):
        if self.active and not self.args.smoke_test:
            try: fan_request(dict(command='auto'))
            except Exception: pass
        if self.logfile: self.logfile.close()
        if self.overlay: self.overlay.destroy()

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--smoke-test',action='store_true'); p.add_argument('--screenshot'); p.add_argument('--theme',choices=THEMES); p.add_argument('--tray',action='store_true'); args=p.parse_args(); App(args).run([])
