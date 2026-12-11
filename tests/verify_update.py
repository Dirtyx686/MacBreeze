"""Build and exercise regressions with no production config or hardware access."""
from pathlib import Path
import os
import subprocess
import json

root = Path(__file__).resolve().parents[1]
out = root / 'build/verification'
out.mkdir(parents=True, exist_ok=True)
framework = Path(os.environ.get('WINDIR', 'C:/Windows')) / 'Microsoft.NET/Framework64/v4.0.30319'
if not (framework/'csc.exe').exists():
    framework = framework.parent.parent/'Framework/v4.0.30319'
compiler = str(framework/'csc.exe')

def compile_to(name, files, main, wpf=False):
    target = out / (name+'.exe')
    command = [compiler, '/nologo', '/target:exe', '/platform:x86', '/main:'+main, '/out:'+str(target), '/win32icon:'+str(root/'resources/MacBreeze.ico')]
    refs = ['System.dll', 'System.Core.dll']
    if wpf:
        refs += ['System.Xaml.dll', 'System.Windows.Forms.dll', 'System.Drawing.dll', 'WPF/WindowsBase.dll', 'WPF/PresentationCore.dll', 'WPF/PresentationFramework.dll']
    command += ['/reference:'+str(framework/name) for name in refs]
    subprocess.run(command+[str(path) for path in files], check=True)
    return target

core = compile_to('CoreRegression', [root/'tests/CoreRegression.cs', root/'src/gui/Smc.cs', root/'src/gui/I18n.cs', root/'src/gui/I18n.Langs.cs', root/'src/gui/PawnIoSetup.cs', root/'src/smccore.cs'], 'MacBreeze.CoreRegression')
subprocess.run([str(core),str(root/'dist/AppleT2Smc.bin')],check=True,timeout=20)

source = (root/'src/gui/App.cs').read_text(encoding='utf-8-sig')
start = source.index('            Loaded += delegate {')
end = source.index('            StateChanged += delegate',start)
source = source[:start]+'            Loaded += delegate { StartRefresh(); };\n'+source[end:]
source = source.replace('Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData)', 'Environment.GetEnvironmentVariable("MACBREEZE_TEST_CONFIG")')
(out/'TestApp.cs').write_text(source,encoding='utf-8-sig')
files = [out/'TestApp.cs',root/'tests/SimulatedSmc.cs',root/'tests/UiRegression.cs']
files += [root/'src/gui'/name for name in ['Designs.cs','I18n.cs','I18n.Langs.cs','SysMon.cs','TrayPeek.cs']]
ui = compile_to('UiRegression', files, 'MacBreeze.UiRegression',True)
cases = [(theme,'en','normal') for theme in ['studio','cockpit','focus','modern','gaming','macos','macosdark','minimal']]
cases += [(theme,'de','normal') for theme in ['studio','cockpit','focus']]
cases += [('studio',lang,'readonly') for lang in ['de','en']]
for theme,lang,mode in cases:
    name = f'{theme}-{lang}-{mode}'
    env = dict(os.environ,MACBREEZE_TEST_CONFIG=str(out/'config'/name))
    subprocess.run([str(ui),theme,lang,mode,str(out/name)],env=env,check=True,timeout=20)
    log = out/'config'/name/'MacBreeze/error.log'
    if log.exists():
        raise RuntimeError('UI error log generated: '+str(log))
(out/'results.json').write_text(json.dumps({'core':'passed','ui_cases':cases,'hardware_access':False,'driver_installation':False,'production_settings_changed':False},indent=2),encoding='utf-8')
print('PASS: core regression checks and 13 native UI cases. Screenshots in build/verification.')
