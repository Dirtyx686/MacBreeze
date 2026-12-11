// Pure regression checks. Never opens an SMC device or installs a driver.
using System;
using System.IO;
using System.Reflection;
using System.Globalization;
namespace MacBreeze {
    public class App { internal static void LogError(string area, Exception error) { throw new Exception(area, error); } }
    class CoreRegression {
        static int checks;
        static void Check(bool condition, string name) { if (!condition) throw new Exception(name); checks++; }
        static double Parse(string value) {
            return (double)typeof(SmcCore).GetMethod("ParseRpm", BindingFlags.NonPublic | BindingFlags.Static).Invoke(null, new object[] { value });
        }
        static void Main(string[] args) {
            foreach (string model in new[] {"MacBookPro15,1", "MacBookPro16,1", "MacBookAir8,1", "MacBookAir9,1", "Macmini8,1", "iMac20,1", "iMacPro1,1", "MacPro7,1"}) Check(Smc.IsT2Identifier(model), "T2 identifier: " + model);
            foreach (string model in new[] {"MacBookPro13,2", "Macmini7,1", "MacPro6,1", "MacPro3,1", "PC", "", null}) Check(!Smc.IsT2Identifier(model), "Legacy/non-T2 identifier");
            Check(!Smc.IsRawAmx(File.ReadAllBytes(args[0])), "Signed module must not be rewrapped");
            Check(Smc.IsRawAmx(new byte[] {6,0,0,0,0xE1,0xF1}), "Raw AMX detection");
            Check(!Smc.IsRawAmx(new byte[] {0,0,0,0,6,0,0,0,0xE1,0xF1}), "Unsigned wrapper must not be doubled");
            Check(!Smc.IsRawAmx(new byte[] {99,0,0,0,0xE1,0xF1}), "Truncated AMX rejected");
            Check(!Smc.IsRawAmx(null), "Null blob rejected");
            foreach (string culture in new[] {"de-DE", "en-US", "fr-FR"}) {
                CultureInfo.CurrentCulture = new CultureInfo(culture);
                Check(Parse("2000.5") == 2000.5, "Invariant RPM parsing in " + culture);
                foreach (string input in new[] {"-1", "0", "NaN", "Infinity", "-Infinity", "1e9999", "2,500", "text", ""}) {
                    bool rejected = false;
                    try { Parse(input); } catch (TargetInvocationException e) { rejected = e.InnerException is ArgumentException; }
                    Check(rejected, "Invalid RPM rejected: " + input);
                }
            }
            // A tampered dependency must be rejected before process creation or temp ACL changes.
            string installer = Path.Combine(AppDomain.CurrentDomain.BaseDirectory, PawnIoSetup.FILE);
            File.WriteAllBytes(installer, new byte[] {0x4D,0x5A,0});
            string message;
            Check(PawnIoSetup.Run(out message) == PawnIoSetup.Outcome.Failed, "Tampered installer rejected");
            Check(!string.IsNullOrEmpty(message), "Installer failure explained");
            File.Delete(installer);
            foreach (var language in I18n.LANGS) {
                I18n.SetLanguage(language[0]);
                Check(I18n.T("controlled by MacBreeze").IndexOf("RPMac", StringComparison.OrdinalIgnoreCase) < 0, "Own brand in " + language[0]);
            }
            I18n.SetLanguage("de");
            Check(I18n.T("Set up T2 connection") == "T2-Verbindung einrichten", "German T2 action");
            Check(I18n.T("controlled by RPMac") == I18n.T("controlled by MacBreeze"), "Legacy translation key keeps German branding");
            Console.WriteLine("PASS: " + checks + " core checks; no hardware access or driver setup.");
        }
    }
}
