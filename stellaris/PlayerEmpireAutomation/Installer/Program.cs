using System.Reflection;
using System.Text.Json;
using System.Windows.Forms;

namespace PlayerEmpireAutomationSetup;

internal static class Program
{
    private const string PluginId = "player-empire-automation";

    [STAThread]
    private static void Main()
    {
        ApplicationConfiguration.Initialize();
        try
        {
            var documents = Environment.GetFolderPath(Environment.SpecialFolder.MyDocuments);
            var root = Path.Combine(documents, "Paradox Interactive", "Stellaris");
            var plugins = Path.Combine(root, "plugins");
            Directory.CreateDirectory(plugins);

            var manifestBytes = ReadResource("Payload.stl-plugin.json");
            using var manifestDoc = JsonDocument.Parse(manifestBytes);
            if (!manifestDoc.RootElement.TryGetProperty("id", out var id) || id.GetString() != PluginId)
                throw new InvalidOperationException("설치 패키지의 플러그인 ID가 일치하지 않습니다.");

            // This exact folder is reserved for this plugin ID. Remove it even if
            // its old manifest is missing, malformed, or has a stale version.
            var target = Path.Combine(plugins, PluginId);
            if (Directory.Exists(target))
                Directory.Delete(target, recursive: true);

            // Remove duplicate installs of this same plugin elsewhere under the
            // plugin root, but never touch folders with another or unknown plugin ID.
            var oldDirs = Directory.EnumerateFiles(plugins, "stl-plugin.json", SearchOption.AllDirectories)
                .Select(Path.GetDirectoryName)
                .Where(p => !string.IsNullOrWhiteSpace(p) &&
                            !string.Equals(Path.GetFullPath(p!), Path.GetFullPath(target),
                                StringComparison.OrdinalIgnoreCase))
                .Distinct()
                .ToList();

            foreach (var dir in oldDirs)
            {
                try
                {
                    using var doc = JsonDocument.Parse(File.ReadAllText(Path.Combine(dir!, "stl-plugin.json")));
                    if (!doc.RootElement.TryGetProperty("id", out var oldId) || oldId.GetString() != PluginId) continue;
                    Directory.Delete(dir!, recursive: true);
                }
                catch (JsonException) { }
            }

            Directory.CreateDirectory(target);
            File.WriteAllBytes(Path.Combine(target, "stl-plugin.json"), manifestBytes);
            File.WriteAllBytes(Path.Combine(target, "stellaris_bridge.dll"), ReadResource("Payload.stellaris_bridge.dll"));
            File.WriteAllBytes(Path.Combine(target, "README_KO.md"), ReadResource("Payload.README_KO.md"));

            using var verifyDoc = JsonDocument.Parse(File.ReadAllBytes(Path.Combine(target, "stl-plugin.json")));
            var installedVersion = verifyDoc.RootElement.GetProperty("version").GetString() ?? "unknown";
            var installedDll = Path.Combine(target, "stellaris_bridge.dll");
            var dllInfo = new FileInfo(installedDll);
            if (installedVersion != "0.1.10" || !dllInfo.Exists || dllInfo.Length < 1024 * 1024)
                throw new InvalidOperationException("설치 후 검증 실패: version=" + installedVersion + ", dll_bytes=" + (dllInfo.Exists ? dllInfo.Length : 0));

            MessageBox.Show("Player Empire Automation " + installedVersion + " 새로 설치 및 파일 검증 완료.\n\n설치 경로:\n" + target + "\n\nDLL 크기: " + dllInfo.Length.ToString("N0") + " bytes\n기존 동일 모드 파일은 삭제 후 새 파일로 교체했습니다. 다른 플러그인과 세이브는 변경하지 않았습니다.\n\n게임과 런처를 완전히 종료한 뒤 다시 실행하고 플러그인을 활성화하세요.",
                "Player Empire Automation 설치 완료", MessageBoxButtons.OK, MessageBoxIcon.Information);
        }
        catch (Exception ex)
        {
            MessageBox.Show("설치하지 못했습니다.\n\n" + ex.Message, "설치 오류", MessageBoxButtons.OK, MessageBoxIcon.Error);
        }
    }

    private static byte[] ReadResource(string name)
    {
        using var stream = Assembly.GetExecutingAssembly().GetManifestResourceStream(name)
            ?? throw new FileNotFoundException("설치 파일 내부 리소스를 찾을 수 없습니다: " + name);
        using var memory = new MemoryStream();
        stream.CopyTo(memory);
        return memory.ToArray();
    }
}