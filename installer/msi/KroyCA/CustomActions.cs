// MSI custom action: find Inkscape 1.x on any drive and set INKSCAPEDIR.
// Same search as tools/inkscape-common.ps1: uninstall keys, App Paths, then
// "Program Files\Inkscape" on every fixed drive. Never fails the install
// itself; the launch condition in Kroy.wxs decides.
using System;
using System.Collections.Generic;
using System.IO;
using Microsoft.Win32;
using WixToolset.Dtf.WindowsInstaller;

namespace KroyCA
{
    public static class CustomActions
    {
        const string Uninstall = @"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall";
        const string AppPath = @"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\inkscape.exe";

        [CustomAction]
        public static ActionResult FindInkscape(Session session)
        {
            try
            {
                foreach (string candidate in Candidates())
                {
                    string root = Clean(candidate);
                    if (IsInkscapeRoot(root))
                    {
                        session["INKSCAPEDIR"] = root;
                        session.Log("Kroy: Inkscape found at " + root);
                        return ActionResult.Success;
                    }
                }
                session.Log("Kroy: Inkscape 1.x not found");
            }
            catch (Exception e)
            {
                session.Log("Kroy: Inkscape search failed: " + e);
            }
            return ActionResult.Success;
        }

        // Early M3 test builds were made with Inno Setup (AppId below, per-user). If one is
        // still installed, run its uninstaller silently, so Apps & Features shows Kroy once.
        // Inno's uninstaller restarts itself from a temp copy, so wait for its key to go.
        const string InnoKey = Uninstall + @"\{6F1C3B52-9E4A-4C7B-A1D5-3B8E2F0C7A41}_is1";

        [CustomAction]
        public static ActionResult RemoveInnoSetupKroy(Session session)
        {
            try
            {
                string exe;
                using (var key = Registry.CurrentUser.OpenSubKey(InnoKey))
                {
                    if (key == null) return ActionResult.Success;
                    exe = Clean(key.GetValue("UninstallString") as string);
                }
                if (string.IsNullOrEmpty(exe) || !File.Exists(exe))
                {
                    session.Log("Kroy: old Inno Setup entry without uninstaller, removing the entry");
                    Registry.CurrentUser.DeleteSubKeyTree(InnoKey, false);
                    return ActionResult.Success;
                }
                session.Log("Kroy: removing old Inno Setup install: " + exe);
                var psi = new System.Diagnostics.ProcessStartInfo(exe, "/VERYSILENT /SUPPRESSMSGBOXES /NORESTART")
                {
                    UseShellExecute = false,
                };
                using (var p = System.Diagnostics.Process.Start(psi)) { p.WaitForExit(60000); }
                for (int i = 0; i < 120; i++)
                {
                    using (var key = Registry.CurrentUser.OpenSubKey(InnoKey))
                    {
                        if (key == null) { session.Log("Kroy: old install removed"); return ActionResult.Success; }
                    }
                    System.Threading.Thread.Sleep(500);
                }
                session.Log("Kroy: old Inno Setup install still registered after 60 s");
            }
            catch (Exception e)
            {
                session.Log("Kroy: removing the old install failed: " + e);
            }
            return ActionResult.Success;
        }

        // Warn when Zadig replaced the cutter's usbprint driver (libusb0 / WinUSB / libusbK).
        // The text comes from the localized KROYDRIVERWARNING property, with {device} and {driver}.
        [CustomAction]
        public static ActionResult CheckCutterDriver(Session session)
        {
            try
            {
                foreach (string pid in new[] { "113A", "113F" })   // Portrait 3, Portrait 4
                {
                    string device = @"VID_0B4D&PID_" + pid;
                    using (var key = Registry.LocalMachine.OpenSubKey(@"SYSTEM\CurrentControlSet\Enum\USB\" + device))
                    {
                        if (key == null) continue;
                        foreach (string instance in key.GetSubKeyNames())
                        {
                            using (var inst = key.OpenSubKey(instance))
                            {
                                var service = inst == null ? null : inst.GetValue("Service") as string;
                                if (string.IsNullOrEmpty(service) ||
                                    string.Equals(service, "usbprint", StringComparison.OrdinalIgnoreCase)) continue;
                                session.Log("Kroy: cutter " + device + " uses driver " + service);
                                string text = (session["KROYDRIVERWARNING"] ?? "")
                                    .Replace("{device}", device).Replace("{driver}", service);
                                var record = new Record(0);
                                record.FormatString = text;
                                session.Message(InstallMessage.Warning | (InstallMessage)MessageButtons.OK
                                                | (InstallMessage)MessageIcon.Information, record);
                                return ActionResult.Success;
                            }
                        }
                    }
                }
            }
            catch (Exception e)
            {
                session.Log("Kroy: driver check failed: " + e);
            }
            return ActionResult.Success;
        }

        static string Clean(string path)
        {
            if (string.IsNullOrEmpty(path)) return "";
            return path.Trim().Trim('"').TrimEnd('\\');
        }

        static bool IsInkscapeRoot(string root)
        {
            if (root.Length == 0) return false;
            try
            {
                return File.Exists(Path.Combine(root, @"bin\inkscape.exe"))
                    && File.Exists(Path.Combine(root, @"bin\python.exe"));
            }
            catch (Exception) { return false; }
        }

        static string RootFromExe(string value)
        {
            if (string.IsNullOrEmpty(value)) return "";
            int comma = value.IndexOf(',');
            if (comma > 0) value = value.Substring(0, comma);
            value = value.Trim().Trim('"');
            try { return Path.GetDirectoryName(Path.GetDirectoryName(value)) ?? ""; }
            catch (Exception) { return ""; }
        }

        static IEnumerable<string> Candidates()
        {
            var hives = new List<RegistryKey>();
            foreach (var view in new[] { RegistryView.Registry64, RegistryView.Registry32 })
            {
                try { hives.Add(RegistryKey.OpenBaseKey(RegistryHive.LocalMachine, view)); } catch (Exception) { }
            }
            try { hives.Add(RegistryKey.OpenBaseKey(RegistryHive.CurrentUser, RegistryView.Default)); } catch (Exception) { }

            foreach (var hive in hives)
            {
                using (var uninstall = hive.OpenSubKey(Uninstall))
                {
                    if (uninstall == null) continue;
                    foreach (string name in uninstall.GetSubKeyNames())
                    {
                        using (var key = uninstall.OpenSubKey(name))
                        {
                            if (key == null) continue;
                            var display = key.GetValue("DisplayName") as string;
                            if (display == null || !display.StartsWith("Inkscape", StringComparison.OrdinalIgnoreCase)) continue;
                            yield return key.GetValue("InstallLocation") as string;
                            yield return RootFromExe(key.GetValue("DisplayIcon") as string);
                        }
                    }
                }
                using (var app = hive.OpenSubKey(AppPath))
                {
                    if (app != null) yield return RootFromExe(app.GetValue("") as string);
                }
            }

            foreach (var drive in DriveInfo.GetDrives())
            {
                if (drive.DriveType != DriveType.Fixed) continue;
                yield return Path.Combine(drive.RootDirectory.FullName, @"Program Files\Inkscape");
                yield return Path.Combine(drive.RootDirectory.FullName, @"Program Files (x86)\Inkscape");
            }
        }
    }
}
