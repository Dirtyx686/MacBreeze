// MacBreeze - signed T2 driver setup. GPL-2.0-only.
// Based on upstream code, Copyright (C) 2026 golirt1; see NOTICE.
using System;
namespace MacBreeze {
    static class PawnIoSetup {
        internal const string FILE = "PawnIO_setup.exe";
        // https://github.com/namazso/PawnIO.Setup/releases/tag/2.2.0 — cambiar los tres a la vez.
        internal const string VERSION = "2.2.0";
        const long EXPECTED_SIZE = 3410960;
        const string EXPECTED_SHA256 = "1F519A22E47187F70A1379A48CA604981C4FCF694F4E65B734AAA74A9FBA3032";
        // -silent: sin ventanas; desde 2.2.0 el código de salida es un error Win32 y 3010 significa
        // "instalado, pero falta reiniciar".
        const string ARGS = "-install -silent";
        const int ERROR_NOT_SUPPORTED = 50;
        const int ERROR_ALREADY_EXISTS = 183;
        const int ERROR_SERVICE_MARKED_FOR_DELETE = 1072;
        const int ERROR_SUCCESS_REBOOT_REQUIRED = 3010;

        public enum Outcome { Installed, InstalledRestart, StillRunning, Failed }

        static string SourcePath {
            get {
                return System.IO.Path.Combine(System.IO.Path.GetDirectoryName(
                    System.Reflection.Assembly.GetExecutingAssembly().Location), FILE);
            }
        }

        public static bool Available {
            get { try { return System.IO.File.Exists(SourcePath); } catch { return false; } }
        }

        // ¿Hay ya un PawnIO instalado, funcione o no? Se mira lo mismo que mira su propio instalador:
        // la entrada de desinstalación, en las dos vistas del registro (el instalador es de 64 bits y
        // MacBreeze de 32). La clave del servicio NO cuenta: el desinstalador de PawnIO la deja atrás
        // junto al driver en el DriverStore, y tomarla por "instalado" escondía el botón para siempre.
        public static bool IsInstalled() {
            try {
                foreach (var view in new[] { Microsoft.Win32.RegistryView.Registry64, Microsoft.Win32.RegistryView.Registry32 })
                    using (var hklm = Microsoft.Win32.RegistryKey.OpenBaseKey(Microsoft.Win32.RegistryHive.LocalMachine, view))
                    using (var k = hklm.OpenSubKey(@"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\PawnIO"))
                        if (k != null) return true;
            } catch { }
            return false;
        }

        // ¿Hay un instalador de PawnIO corriendo ahora mismo (de un intento anterior, o de otra app)?
        // Dos a la vez pueden registrar dos dispositivos PawnIO.
        static bool SetupRunning() {
            try { return System.Diagnostics.Process.GetProcessesByName("PawnIO_setup").Length > 0; } catch { return false; }
        }

        // Carpetas de intentos que no terminaron (MacBreeze cerrado a mitad, o un instalador que tardó
        // más que la espera): se borran a la hora, cuando seguro que ya no se están usando.
        static void SweepOldFolders(string root) {
            try {
                foreach (string old in System.IO.Directory.GetDirectories(root, "MacBreeze-PawnIO-*"))
                    try { if (System.IO.Directory.GetCreationTimeUtc(old) < DateTime.UtcNow.AddHours(-1)) System.IO.Directory.Delete(old, true); } catch { }
            } catch { }
        }

        // PawnIO necesita Windows 10 1809 (build 17763) o posterior, de 64 bits.
        public static bool WindowsSupported() {
            if (!Environment.Is64BitOperatingSystem) return false;
            try {
                using (var k = Microsoft.Win32.Registry.LocalMachine.OpenSubKey(@"SOFTWARE\Microsoft\Windows NT\CurrentVersion")) {
                    object b = (k == null) ? null : k.GetValue("CurrentBuildNumber");
                    int build;
                    return b != null && int.TryParse(b.ToString(), out build) && build >= 17763;
                }
            } catch { return false; }
        }

        // Ejecuta el instalador y espera a que termine. 'message' explica el fallo, si lo hay.
        public static Outcome Run(out string message) {
            message = null;
            string dir = null;
            bool stillRunning = false;
            try {
                // Solo la copia exacta que se distribuyó: MacBreeze corre elevado, y la carpeta del zip
                // suele ser escribible por el usuario.
                byte[] data = System.IO.File.ReadAllBytes(SourcePath);
                string hash;
                using (var sha = new System.Security.Cryptography.SHA256CryptoServiceProvider())
                    hash = BitConverter.ToString(sha.ComputeHash(data)).Replace("-", "");
                if (data.Length != EXPECTED_SIZE || !string.Equals(hash, EXPECTED_SHA256, StringComparison.OrdinalIgnoreCase)) {
                    message = I18n.T("{0} is not the official PawnIO {1} installer that came with MacBreeze. Install PawnIO from pawnio.eu instead.", FILE, VERSION);
                    return Outcome.Failed;
                }
                if (SetupRunning()) {
                    message = I18n.T("PawnIO's installer is already running. Wait for it to finish.");
                    return Outcome.StillRunning;
                }

                // Y se ejecuta desde una carpeta que solo SYSTEM y los administradores pueden tocar: el
                // instalador corre elevado y carga newdev.dll de su propia carpeta antes que de System32,
                // así que no puede arrancar desde un sitio donde el usuario (o lo que corra como él)
                // pueda dejar una DLL o cambiar el .exe entre la comprobación y la ejecución.
                var acl = new System.Security.AccessControl.DirectorySecurity();
                acl.SetAccessRuleProtection(true, false);
                foreach (var sidType in new[] { System.Security.Principal.WellKnownSidType.LocalSystemSid,
                                                System.Security.Principal.WellKnownSidType.BuiltinAdministratorsSid }) {
                    acl.AddAccessRule(new System.Security.AccessControl.FileSystemAccessRule(
                        new System.Security.Principal.SecurityIdentifier(sidType, null),
                        System.Security.AccessControl.FileSystemRights.FullControl,
                        System.Security.AccessControl.InheritanceFlags.ContainerInherit | System.Security.AccessControl.InheritanceFlags.ObjectInherit,
                        System.Security.AccessControl.PropagationFlags.None,
                        System.Security.AccessControl.AccessControlType.Allow));
                }
                string root = System.IO.Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.Windows), "Temp");
                SweepOldFolders(root);
                dir = System.IO.Path.Combine(root, "MacBreeze-PawnIO-" + Guid.NewGuid().ToString("N"));
                System.IO.Directory.CreateDirectory(dir, acl);
                string exe = System.IO.Path.Combine(dir, FILE);
                System.IO.File.WriteAllBytes(exe, data);

                // MacBreeze ya corre elevado, así que el instalador hereda los permisos sin otro aviso.
                var psi = new System.Diagnostics.ProcessStartInfo(exe, ARGS) {
                    UseShellExecute = false, CreateNoWindow = true, WorkingDirectory = dir
                };
                int code;
                using (var p = System.Diagnostics.Process.Start(psi)) {
                    // Nunca se mata a medias: un driver a medio instalar es peor que esperar.
                    if (!p.WaitForExit(5 * 60 * 1000)) {
                        stillRunning = true;
                        message = I18n.T("PawnIO's installer is still running. Wait for it to finish, then reopen MacBreeze.");
                        return Outcome.StillRunning;
                    }
                    code = p.ExitCode;
                }
                switch (code) {
                    case 0: return Outcome.Installed;
                    case ERROR_SUCCESS_REBOOT_REQUIRED: return Outcome.InstalledRestart;
                    case ERROR_SERVICE_MARKED_FOR_DELETE:
                        message = I18n.T("an earlier PawnIO removal is still waiting for a restart. Restart Windows, then try again.");
                        return Outcome.Failed;
                    case ERROR_ALREADY_EXISTS:
                        message = I18n.T("PawnIO is already installed. Restart Windows; if MacBreeze still can't reach it, reinstall PawnIO from pawnio.eu.");
                        return Outcome.Failed;
                    case ERROR_NOT_SUPPORTED:
                        message = I18n.T("PawnIO needs 64-bit Windows 10 1809 or later.");
                        return Outcome.Failed;
                    default:
                        message = I18n.T("PawnIO's installer failed (code {0}: {1}).", code, new System.ComponentModel.Win32Exception(code).Message);
                        return Outcome.Failed;
                }
            } catch (Exception ex) {
                App.LogError("PawnIoSetup", ex);
                message = ex.Message;
                return Outcome.Failed;
            } finally {
                // Si el instalador sigue corriendo, su carpeta se queda: se está ejecutando desde ella.
                if (dir != null && !stillRunning) { try { System.IO.Directory.Delete(dir, true); } catch { } }
            }
        }
    }

}
