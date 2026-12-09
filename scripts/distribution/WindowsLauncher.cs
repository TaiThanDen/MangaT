using System;
using System.Diagnostics;
using System.IO;
using System.Threading.Tasks;
using System.Windows.Forms;

internal static class WindowsLauncher
{
#if NATIVE_HOST
    private static async Task Pump(Stream source, Stream target)
    {
        var buffer = new byte[4096];
        int count;
        while ((count = await source.ReadAsync(buffer, 0, buffer.Length)) != 0)
        {
            await target.WriteAsync(buffer, 0, count);
            await target.FlushAsync();
        }
    }

    private static async Task ForwardInput(Stream target)
    {
        using (target)
            await Pump(Console.OpenStandardInput(), target);
    }
#endif

    [STAThread]
    private static int Main(string[] args)
    {
        string bundle = AppDomain.CurrentDomain.BaseDirectory;
        string entry = Path.Combine(bundle, "mangat_entry.py");
        var start = new ProcessStartInfo
        {
            WorkingDirectory = bundle,
            Arguments = "-I -B \"" + entry + "\"",
            UseShellExecute = false,
            CreateNoWindow = true
        };
        try
        {
#if NATIVE_HOST
            if (args.Length == 0 || !System.Text.RegularExpressions.Regex.IsMatch(
                args[0], "\\Achrome-extension://[a-p]{32}/\\z"))
                return 1;
            start.FileName = Path.Combine(bundle, "python", "python.exe");
            start.Arguments += " --native " + args[0];
            // .NET Framework creates a StreamWriter for redirected stdin.
            // Suppress its preamble so Python receives the binary frame unchanged.
            Console.InputEncoding = new System.Text.UnicodeEncoding(false, false);
            start.RedirectStandardInput = true;
            start.RedirectStandardOutput = true;
            using (var process = Process.Start(start))
            {
                var input = ForwardInput(process.StandardInput.BaseStream);
                var output = Pump(process.StandardOutput.BaseStream, Console.OpenStandardOutput());
                output.GetAwaiter().GetResult();
                process.WaitForExit();
                return process.ExitCode;
            }
#else
            start.FileName = Path.Combine(bundle, "python", "pythonw.exe");
            using (var process = Process.Start(start))
                return 0;
#endif
        }
        catch (Exception exception)
        {
#if NATIVE_HOST
            Console.Error.WriteLine(exception.Message);
#else
            MessageBox.Show(exception.Message, "MangaT", MessageBoxButtons.OK, MessageBoxIcon.Error);
#endif
            return 1;
        }
    }
}
