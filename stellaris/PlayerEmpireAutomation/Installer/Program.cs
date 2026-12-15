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
            var backups = Path.Combine(root, "plugin-backups");
            Directory.CreateDirectory(plugins);
            Directory.CreateDirectory(backups);

            var manifestBytes = ReadResource("Payload.stl-plugin.json");
            using var manifestDoc = JsonDocument.Parse(manifestBytes);
            if (!manifestDoc.RootElement.TryGetProperty("id", out var id) || id.GetString() != PluginId)
                throw new InvalidOperationException("설치 패키지의 플러그인 ID가 일치하지 않습니다.");

            var timestamp = DateTime.Now.ToString("yyyyMMdd_HHmmss");
            var oldDirs = Directory.EnumerateFiles(plugins, "stl-plugin.json", SearchOption.AllDirectories)
                .Select(Path.GetDirectoryName).Where(p => !string.IsNullOrWhiteSpace(p)).Distinct().ToList();

            foreach (var dir in oldDirs)
            {
                try
                {
                    using var doc = JsonDocument.Parse(File.ReadAllText(Path.Combine(dir!, "stl-plugin.json")));
                    if (!doc.RootElement.TryGetProperty("id", out var oldId) || oldId.GetString() != PluginId) continue;
                    var dest = Path.Combine(backups, timestamp + "_" + Path.GetFileName(dir));
                    Directory.Move(dir!, dest);
                }
                catch (JsonException) { }
            }

            var target = Path.Combine(plugins, "PlayerEmpireAutomation");
            if (Directory.Exists(target))
                throw new InvalidOperationException("설치 대상 폴더가 이미 존재하지만 모드 소유권을 확인하지 못했습니다. 다른 파일을 보호하기 위해 설치를 중단했습니다.");

            Directory.CreateDirectory(target);
            File.WriteAllBytes(Path.Combine(target, "stl-plugin.json"), manifestBytes);
            File.WriteAllBytes(Path.Combine(target, "stellaris_bridge.dll"), ReadResource("Payload.stellaris_bridge.dll"));
            File.WriteAllBytes(Path.Combine(target, "README_KO.md"), ReadResource("Payload.README_KO.md"));

            MessageBox.Show("Player Empire Automation 설치가 완료되었습니다.\n기존 동일 모드 버전은 백업했으며 다른 모드와 세이브는 변경하지 않았습니다.\n\n게임을 실행하고 런처에서 플러그인을 활성화하세요.",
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