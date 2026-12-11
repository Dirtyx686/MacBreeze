// Native WPF integration test with simulated SMC and isolated config.
using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using System.Windows;
using System.Windows.Controls;
using System.Windows.Media;
using System.Windows.Media.Imaging;
using System.Windows.Threading;
namespace MacBreeze {
    class UiRegression {
        const BindingFlags Private = BindingFlags.Instance | BindingFlags.NonPublic;
        static object Field(object obj, string name) { return obj.GetType().GetField(name, BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic).GetValue(obj); }
        static object Call(MainWindow window, string name, params object[] args) { return typeof(MainWindow).GetMethod(name, Private).Invoke(window, args); }
        static void Check(bool condition, string message) { if (!condition) throw new Exception(message); }
        static void Capture(MainWindow window, string path) {
            window.UpdateLayout();
            var bitmap = new RenderTargetBitmap((int)window.ActualWidth, (int)window.ActualHeight, 96, 96, PixelFormats.Pbgra32);
            bitmap.Render(window);
            var encoder = new PngBitmapEncoder(); encoder.Frames.Add(BitmapFrame.Create(bitmap));
            using (var file = File.Create(path)) encoder.Save(file);
        }
        static void CheckBrand(DependencyObject node) {
            var text = node as TextBlock;
            if (text != null) Check(text.Text.IndexOf("RPMac", StringComparison.OrdinalIgnoreCase) < 0, "Upstream brand visible in UI: " + text.Text);
            for (int i = 0; i < VisualTreeHelper.GetChildrenCount(node); i++) CheckBrand(VisualTreeHelper.GetChild(node,i));
        }
        [STAThread] static void Main(string[] args) {
            Settings.Theme = args[0]; Settings.Language = args[1]; Settings.WinW = 1280; Settings.WinH = 900;
            Smc.WritesAllowed = args[2] != "readonly"; Smc.IsT2Model = !Smc.WritesAllowed; Smc.PawnIoMissing = !Smc.WritesAllowed;
            var app = new Application(); var window = new MainWindow();
            window.ShowActivated = false; window.ShowInTaskbar = false; window.Left = -20000; window.Top = -20000; window.Width = 1280; window.Height = 900;
            var banner = new TextBlock { Text = "MACBREEZE 2.2 UI PREVIEW - SIMULATED READINGS - NO HARDWARE CONNECTION", Background = Brushes.DarkSlateGray, Foreground = Brushes.White, Padding = new Thickness(12,4,12,4), FontSize = 11 };
            DockPanel.SetDock(banner, Dock.Top); ((DockPanel)window.Content).Children.Insert(0,banner);
            var timer = new DispatcherTimer { Interval = TimeSpan.FromMilliseconds(800) };
            timer.Tick += delegate {
                timer.Stop();
                try {
                    Check(Look.Keys.Length == 8, "Eight designs retained");
                    Check(window.Icon != null, "MacBreeze icon loaded");
                    if (Smc.WritesAllowed) {
                        Settings.CustomSensors["TX01"] = "Test sensor one";
                        typeof(MainWindow).GetMethod("RebuildSensorList", BindingFlags.Static | BindingFlags.NonPublic).Invoke(null,null);
                        Settings.CustomSensors["TX02"] = "Test sensor two";
                        typeof(MainWindow).GetMethod("RebuildSensorList", BindingFlags.Static | BindingFlags.NonPublic).Invoke(null,null);
                        var sensors = (string[][])typeof(MainWindow).GetField("SENSORS", BindingFlags.Static | BindingFlags.NonPublic).GetValue(null);
                        Check(Array.Exists(sensors,s => s[0] == "TX01") && Array.Exists(sensors,s => s[0] == "TX02"), "Earlier custom sensor retained");
                        Settings.CustomSensors.Clear();
                        typeof(MainWindow).GetMethod("RebuildSensorList", BindingFlags.Static | BindingFlags.NonPublic).Invoke(null,null);
                        var fan = ((IList)Field(window,"fans"))[0];
                        var combo = (ComboBox)Field(fan,"CurveSensor");
                        foreach (ComboBoxItem item in combo.Items) if ((item.Tag as string) == "TC0D") combo.SelectedItem = item;
                        fan.GetType().GetField("CurMode").SetValue(fan,"curve");
                        fan.GetType().GetField("CurveSensorKey").SetValue(fan,null);
                        var saved = (string[])Call(window,"FanStateToArray",fan);
                        Check(saved[2] == "TC0D", "Unsaved curve remembers selected sensor");
                        Call(window,"ApplyFanState",fan,new string[] {"curve","0","","40,2160;80,5927"});
                        Check((string)Field(fan,"CurveSensorKey") == "__highest__", "Legacy empty curve sensor restored safely");
                        Call(window,"SetMode",fan,"auto");
                        ((List<string>)Field(window,"rawKeys")).AddRange(new[] {"TC0D","TG0D","TB0T"});
                        Call(window,"ToggleAll");
                        var labels = (Dictionary<string,TextBlock>)Field(window,"allLabels");
                        Check(labels.ContainsKey("TC0D") && !labels.ContainsKey("CPU Die"), "Raw rows indexed by SMC key, not sensor name");
                        Call(window,"ToggleAll");
                    } else {
                        Check(Field(window,"pawnIoOffer") != null, "Missing T2 driver offers separate setup");
                    }
                    Call(window,"ShowPage","fans"); window.UpdateLayout(); CheckBrand(window);
                    Capture(window,args[3]+".png");
                    Call(window,"ShowPage","settings");
                    var pages = (Dictionary<string,ScrollViewer>)Field(window,"pages");
                    pages["settings"].ScrollToBottom(); window.UpdateLayout(); CheckBrand(window);
                    Capture(window,args[3]+"-settings.png");
                    Settings.Accent = "#1765B5"; Settings.Theme=args[0]; Settings.StartupPreset="Saved profile"; Settings.Save();
                    Settings.Accent = ""; Settings.StartupPreset=null; Settings.Load();
                    Check(Settings.Accent == "#1765B5" && Settings.Theme==args[0] && Settings.StartupPreset=="Saved profile", "Colors, layout and startup profile persist");
                    Settings.Accent = "#FFFFFF"; Call(window,"ApplyTheme",args[0]);
                    Check(MainWindow.ACCENT_TEXT.Color == Colors.Black, "Dark text on light accent");
                    Settings.Accent = "#000000"; Call(window,"ApplyTheme",args[0]);
                    Check(MainWindow.ACCENT_TEXT.Color == Colors.White, "Light text on dark accent");
                    Console.WriteLine("PASS: " + args[0] + " / " + args[1] + " / " + args[2]);
                } catch (Exception error) { Console.Error.WriteLine(error); Environment.ExitCode = 1; }
                finally { window.GetType().GetField("quitting",Private).SetValue(window,true); app.Shutdown(); }
            };
            window.Show(); timer.Start(); app.Run();
        }
    }
}
