// MacBreeze installer, GPL-2.0-only. No driver or boot-setting changes.
using System;
using System.IO;
using System.IO.Compression;
using System.Reflection;
using System.Windows.Forms;
using Microsoft.Win32;
[assembly: AssemblyVersion("2.2.0.0")]
[assembly: AssemblyFileVersion("2.2.0.0")]
[assembly: AssemblyProduct("MacBreeze")]
class Setup {
    static bool German { get { return System.Globalization.CultureInfo.CurrentUICulture.TwoLetterISOLanguageName == "de"; } }
    static string L(string de, string en) { return German ? de : en; }
    static string Destination { get { return Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "Programs", "MacBreeze"); } }
    static Stream Payload() { return Assembly.GetExecutingAssembly().GetManifestResourceStream("payload.zip"); }
    [STAThread] static int Main(string[] args) {
        if (Array.IndexOf(args, "/verify") >= 0) {
            using (var stream=Payload()) using (var zip=new ZipArchive(stream)) {
                foreach (string required in new[] {"MacBreeze.exe", "MacBreeze.exe.config", "smccore.exe", "inpout32.dll", "AppleT2Smc.bin", "PawnIO_setup.exe", "LICENSE.txt", "NOTICE.txt", "NOTICE-PawnIO-Setup.txt"})
                    if (zip.GetEntry(required) == null) return 2;
                foreach(var entry in zip.Entries) { if(Path.GetFileName(entry.FullName)!=entry.FullName) return 3; using(var input=entry.Open()) input.CopyTo(Stream.Null); }
            }
            return 0;
        }
        Application.EnableVisualStyles();
        if(Array.IndexOf(args,"/uninstall")>=0) return Uninstall();
        var window=new Form { Text="MacBreeze 2.2 Setup", Width=620, Height=440, StartPosition=FormStartPosition.CenterScreen, FormBorderStyle=FormBorderStyle.FixedDialog, MaximizeBox=false, BackColor=System.Drawing.Color.FromArgb(241,245,245), ForeColor=System.Drawing.Color.FromArgb(24,53,59), Font=new System.Drawing.Font("Segoe UI",10), AutoScaleMode=AutoScaleMode.Dpi };
        try { window.Icon=System.Drawing.Icon.ExtractAssociatedIcon(Assembly.GetExecutingAssembly().Location); } catch { }
        var logo=new PictureBox {Left=28,Top=24,Width=56,Height=56,SizeMode=PictureBoxSizeMode.Zoom};
        using(var resource=Assembly.GetExecutingAssembly().GetManifestResourceStream("logo.png"))
            if(resource!=null) using(var source=System.Drawing.Image.FromStream(resource)) logo.Image=new System.Drawing.Bitmap(source);
        var title=new Label { Text="MacBreeze 2.2", Left=102,Top=23,Width=460,Height=42,Font=new System.Drawing.Font("Segoe UI",21,System.Drawing.FontStyle.Bold) };
        var info=new Label { Text=L("Studio · Cockpit · Fokus · eigene Akzentfarben\n\nInstallation / Update für dein Windows-Benutzerkonto.\nProfile, Design und Farben bleiben erhalten.\n\nDie T2-Einrichtung mit regulärem PawnIO wird separat in der App\nangeboten. Dieses Setup ändert keine Treiber oder Startsicherheit.","Studio · Cockpit · Focus · custom accent colors\n\nInstall / update for your Windows account.\nProfiles, design and colors are preserved.\n\nT2 setup with regular PawnIO is offered separately in the app.\nThis setup changes no drivers or boot-security settings."),Left=28,Top=100,Width=550,Height=145 };
        var location=new Label { Text=L("Ziel: ","Location: ")+Destination,Left=28,Top=260,Width=550,Height=48 };
        var install=new Button { Text=L("Installieren / Update","Install / update"),Left=350,Top=325,Width=225,Height=42,BackColor=System.Drawing.Color.FromArgb(17,119,111),ForeColor=System.Drawing.Color.White,FlatStyle=FlatStyle.Flat };
        install.Click+=delegate {
            if (System.Diagnostics.Process.GetProcessesByName("MacBreeze").Length > 0) {
                MessageBox.Show(window,L("Bitte MacBreeze zuerst über das Symbol neben der Uhr → Beenden schließen.","Please exit MacBreeze from its system-tray menu first."),"MacBreeze");
                return;
            }
            install.Enabled=false;
            try {
                using(var stream=Payload()) using(var zip=new ZipArchive(stream)) {
                    // A fixed per-user location; only declared payload files are written.
                    Directory.CreateDirectory(Destination);
                    foreach(var entry in zip.Entries) {
                        if(Path.GetFileName(entry.FullName)!=entry.FullName) throw new InvalidDataException("Ungültiger Paketpfad.");
                        string target=Path.Combine(Destination,entry.FullName);
                        using(var input=entry.Open()) using(var output=new FileStream(target,FileMode.Create,FileAccess.Write)) input.CopyTo(output);
                    }
                }
                File.Copy(Assembly.GetExecutingAssembly().Location,Path.Combine(Destination,"Uninstall.exe"),true);
                Shortcut(Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.Programs),"MacBreeze.lnk"));
                using(var key=Registry.CurrentUser.CreateSubKey(@"Software\Microsoft\Windows\CurrentVersion\Uninstall\MacBreeze")) {
                    key.SetValue("DisplayName","MacBreeze"); key.SetValue("DisplayVersion","2.2");
                    key.SetValue("DisplayIcon",Path.Combine(Destination,"MacBreeze.exe"));
                    key.SetValue("URLInfoAbout","https://github.com/Dirtyx686/MacBreeze");
                    key.SetValue("InstallLocation",Destination); key.SetValue("Publisher","MacBreeze contributors");
                    key.SetValue("UninstallString","\""+Path.Combine(Destination,"Uninstall.exe")+"\" /uninstall");
                    key.SetValue("NoModify",1); key.SetValue("NoRepair",1);
                }
                MessageBox.Show(window,L("MacBreeze 2.2 ist installiert.\nStarte es über das Windows-Startmenü.\nDie App fordert Administratorrechte an.","MacBreeze 2.2 is installed.\nOpen it from the Windows Start menu.\nThe app requests administrator access."),"MacBreeze");
                window.Close();
            } catch(Exception error) { MessageBox.Show(window,L("Installation fehlgeschlagen: ","Installation failed: ")+error.Message); install.Enabled=true; }
        };
        window.Controls.AddRange(new Control[]{logo,title,info,location,install}); Application.Run(window); if(logo.Image!=null)logo.Image.Dispose(); return 0;
    }
    static void Shortcut(string path) {
        var type=Type.GetTypeFromProgID("WScript.Shell"); var shell=Activator.CreateInstance(type);
        var shortcut=type.InvokeMember("CreateShortcut",BindingFlags.InvokeMethod,null,shell,new object[]{path});
        var st=shortcut.GetType(); st.InvokeMember("TargetPath",BindingFlags.SetProperty,null,shortcut,new object[]{Path.Combine(Destination,"MacBreeze.exe")});
        st.InvokeMember("WorkingDirectory",BindingFlags.SetProperty,null,shortcut,new object[]{Destination});
        st.InvokeMember("Save",BindingFlags.InvokeMethod,null,shortcut,null);
        System.Runtime.InteropServices.Marshal.ReleaseComObject(shortcut); System.Runtime.InteropServices.Marshal.ReleaseComObject(shell);
    }
    static int Uninstall() {
        if (System.Diagnostics.Process.GetProcessesByName("MacBreeze").Length > 0) {
            MessageBox.Show(L("Bitte MacBreeze zuerst beenden.","Please exit MacBreeze first.")); return 1;
        }
        if(MessageBox.Show(L("MacBreeze-Programmdateien entfernen?\n\nBeende zuvor die App und schalte ihren Autostart aus.\nEinstellungen, geplante Aufgaben und PawnIO bleiben erhalten.","Remove the MacBreeze program files?\n\nExit the app and disable its startup first.\nSettings, scheduled tasks and PawnIO are retained."),"MacBreeze",MessageBoxButtons.YesNo,MessageBoxIcon.Question,MessageBoxDefaultButton.Button2)!=DialogResult.Yes) return 0;
        try {
            using(var stream=Payload()) using(var zip=new ZipArchive(stream)) foreach(var entry in zip.Entries) {
                if(Path.GetFileName(entry.FullName)!=entry.FullName) throw new InvalidDataException();
                string path=Path.Combine(Destination,entry.FullName); if(File.Exists(path))File.Delete(path);
            }
            string shortcut=Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.Programs),"MacBreeze.lnk");if(File.Exists(shortcut))File.Delete(shortcut);
            Registry.CurrentUser.DeleteSubKeyTree(@"Software\Microsoft\Windows\CurrentVersion\Uninstall\MacBreeze",false);
            MessageBox.Show(L("Programm entfernt. Uninstall.exe bleibt als letzte Datei im Installationsordner und kann nach dem Schließen gelöscht werden. Persönliche Einstellungen bleiben erhalten.","Program removed. Uninstall.exe remains in the installation folder and can be deleted after closing. Personal settings are retained."));return 0;
        }catch(Exception error){MessageBox.Show(L("Entfernen fehlgeschlagen: ","Removal failed: ")+error.Message);return 1;}
    }
}
