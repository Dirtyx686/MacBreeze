// Test-only device substitutes. No native driver, registry, installer or fan access.
using System;
using System.Collections.Generic;
namespace MacBreeze {
    public struct FanInfo { public int Index; public double Actual, Min, Max, Target; public bool Forced; }
    public static class Smc {
        public static bool WritesAllowed=true, RevalidationAllowed=false, SmcUnresponsive=false, IsT2Model=false, PawnIoMissing=false;
        public static string MmioError="", SafetyReason="Simulated hardware session.";
        public static bool IsInpOutDriverOpen() { return true; }
        public static bool Validate() { return WritesAllowed; }
        public static void Cleanup() { }
        public static bool TakeRecovered() { return false; }
        public static List<FanInfo> GetFans() {
            if (!WritesAllowed) return new List<FanInfo>();
            return new List<FanInfo> {new FanInfo {Index=0, Actual=3600, Min=2160, Max=5927, Target=3600}, new FanInfo {Index=1, Actual=3240, Min=2000, Max=5489, Target=3240}};
        }
        public static string FanName(int i) { return i==0 ? "Left" : "Right"; }
        public static void SetFanAuto(int i) { }
        public static void SetFanMax(int i) { }
        public static void SetFanRpm(int i,double rpm) { }
        public static List<string> EnumTempKeys() { return new List<string> {"TC0D","TG0D","TB0T"}; }
        public static string TempName(string key) { return key=="TC0D" ? "CPU Die" : key; }
        public static double ReadTemp(string key) { return key=="TC0D" ? 62 : key=="TG0D" ? 54 : key=="TB0T" ? 31 : double.NaN; }
    }
    static class PawnIoSetup {
        public enum Outcome {Installed,InstalledRestart,StillRunning,Failed}
        public static bool IsInstalled() { return false; }
        public static bool WindowsSupported() { return true; }
        public static bool Available { get { return true; } }
        public static Outcome Run(out string error) { throw new Exception("A UI regression test attempted driver setup."); }
    }
}
