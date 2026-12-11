#!/usr/bin/python3
"""Register the Ubuntu app and its panel integration for the current user."""
import shutil
import subprocess
from pathlib import Path
from gi.repository import Gio
root=Path(__file__).resolve().parent
app='MacBreeze'
label='macbreeze-linux'
linux=root/app/'Linux'
applications=Path.home()/'.local/share/applications'
applications.mkdir(parents=True,exist_ok=True)
icons=Path.home()/'.local/share/icons'
icons.mkdir(parents=True,exist_ok=True)
shutil.copy2(linux/(app.lower()+'.png'),icons/(label+'.png'))
entry=applications/(label+'.desktop')
entry.write_text(f'[Desktop Entry]\nType=Application\nName={app} · Ubuntu\nExec=/usr/bin/python3 "{linux/(app.lower()+".py")}"\nIcon={icons/(label+".png")}\nTerminal=false\nCategories=Utility;\nNoDisplay=false\nStartupNotify=false\n')
entry.chmod(0o755)
subprocess.run(['update-desktop-database',str(applications)],check=True)
print(app+' is available in Applications.')
