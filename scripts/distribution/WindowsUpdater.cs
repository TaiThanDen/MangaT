using System;
using System.Diagnostics;
using System.IO;
using System.Security.Cryptography;
using System.Windows.Forms;

internal static class WindowsUpdater
{
    private static bool WaitForDesktop(int pid)
    {
        try
        {
            using (var desktop = Process.GetProcessById(pid))
                return desktop.WaitForExit(180000);
        }
        catch (ArgumentException)
        {
            return true; // The desktop already exited.
        }
    }

    private static int Install(string download, string digest, string installDir, string version)
    {
        using (var sha = SHA256.Create())
        using (var stream = File.OpenRead(download))
        {
            var actual = BitConverter.ToString(sha.ComputeHash(stream)).Replace("-", "");
            if (!String.Equals(digest, actual, StringComparison.OrdinalIgnoreCase))
                return 1;
            // Keep the verified installer open for reading while Setup runs.
            var start = new ProcessStartInfo(download)
            {
                Arguments = "/SILENT /SUPPRESSMSGBOXES /NORESTART /RESTARTEXITCODE=3010 " +
                            "/NOCLOSEAPPLICATIONS /DIR=\"" + installDir + "\"",
                UseShellExecute = false,
                WorkingDirectory = Path.GetDirectoryName(download)
            };
            using (var setup = Process.Start(start))
            {
                setup.WaitForExit();
                if (setup.ExitCode != 0)
                    return setup.ExitCode;
                string versionFile = Path.Combine(installDir, "runtime", "packaging", "VERSION");
                return File.ReadAllText(versionFile).Trim() == version ? 0 : 1;
            }
        }
    }

    [STAThread]
    private static int Main(string[] args)
    {
        if (args.Length != 5)
            return 1;
        string launcher = args[0];
        string download = args[1];
        string directory = Path.GetDirectoryName(download);
        string ready = Path.Combine(directory, "ready");
        if (!WaitForDesktop(Int32.Parse(args[4])) || !File.Exists(ready) || File.ReadAllText(ready) != "1")
            return 1;

        int result = 1;
        try
        {
            result = Install(download, args[2], Path.GetDirectoryName(launcher), args[3]);
        }
        catch (Exception)
        {
            // Reopen MangaT and report the failure in its selected language.
        }
        finally
        {
            try { File.Delete(download); File.Delete(ready); }
            catch (IOException) { }
            catch (UnauthorizedAccessException) { }
        }

        try
        {
            var start = new ProcessStartInfo(launcher)
            {
                UseShellExecute = false,
                WorkingDirectory = Path.GetDirectoryName(launcher)
            };
            start.EnvironmentVariables["MANGAT_UPDATE_RESULT"] = result.ToString();
            start.EnvironmentVariables["MANGAT_UPDATE_CLEANUP"] = directory;
            using (Process.Start(start)) { }
        }
        catch (Exception error)
        {
            MessageBox.Show(error.Message, "MangaT", MessageBoxButtons.OK, MessageBoxIcon.Error);
            return 1;
        }
        return result;
    }
}
