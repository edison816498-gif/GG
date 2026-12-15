using System.Diagnostics;
using System.Reflection;
using System.Text.Json;
using System.Windows.Forms;

namespace PlayerEmpireAutomationSetup;

internal static class Program
{
    private const string PluginId = "player-empire-automation";
    private const string Version = "0.1.11";

    [STAThread]
    private static void Main()
    {
        ApplicationConfiguration.Initialize();
        string step = "초기화";
        string? activePath = null;
        try
        {
            if (Process.GetProcessesByName("stellaris").Length > 0)
                throw new InvalidOperationException("Stellaris 게임이 실행 중입니다. 게임을 완전히 종료한 뒤 설치 프로그램을 다시 실행해 주세요.");

            step = "설치 패키지 확인";
            var manifestBytes = ReadResource("Payload.stl-plugin.json");
            using var manifestDoc = JsonDocument.Parse(manifestBytes);
            if (!manifestDoc.RootElement.TryGetProperty("id", out var id) || id.GetString() != PluginId)
                throw new InvalidOperationException("설치 패키지의 플러그인 ID가 일치하지 않습니다.");
            if (manifestDoc.RootElement.GetProperty("version").GetString() != Version)
                throw new InvalidOperationException("설치 패키지 버전이 " + Version + "이 아닙니다.");

            step = "Stellaris 플러그인 폴더 확인";
            var documents = Environment.GetFolderPath(Environment.SpecialFolder.MyDocuments);
            var plugins = Path.Combine(documents, "Paradox Interactive", "Stellaris", "plugins");
            Directory.CreateDirectory(plugins);

            var target = Path.Combine(plugins, PluginId);
            var legacy = Path.Combine(plugins, "PlayerEmpireAutomation");
            var stage = Path.Combine(plugins, PluginId + ".installing");
            activePath = target;

            // Never recursively enumerate the entire plugins tree. Only touch
            // these two historical folder names belonging to this mod.
            step = "이전 설치 임시 폴더 정리";
            DeleteKnownFolder(stage, allowMissingManifest: true);

            step = "구버전 폴더 확인";
            if (Directory.Exists(legacy) &&
                !string.Equals(Path.GetFullPath(legacy), Path.GetFullPath(target), StringComparison.OrdinalIgnoreCase))
            {
                var legacyManifest = Path.Combine(legacy, "stl-plugin.json");
                if (!File.Exists(legacyManifest))
                    throw new InvalidOperationException("구버전 폴더에 모드 ID 확인 파일이 없습니다. 다른 파일 보호를 위해 삭제하지 않았습니다. 경로: " + legacy);
                using var oldDoc = JsonDocument.Parse(File.ReadAllBytes(legacyManifest));
                if (!oldDoc.RootElement.TryGetProperty("id", out var oldId) || oldId.GetString() != PluginId)
                    throw new InvalidOperationException("구버전 폴더가 이 모드 소유가 아닙니다. 다른 파일 보호를 위해 삭제하지 않았습니다. 경로: " + legacy);
                DeleteKnownFolder(legacy, allowMissingManifest: false);
            }

            step = "기존 동일 모드 교체";
            DeleteKnownFolder(target, allowMissingManifest: true);

            step = "새 파일 준비";
            Directory.CreateDirectory(stage);
            File.WriteAllBytes(Path.Combine(stage, "stl-plugin.json"), manifestBytes);
            File.WriteAllBytes(Path.Combine(stage, "stellaris_bridge.dll"), ReadResource("Payload.stellaris_bridge.dll"));
            File.WriteAllBytes(Path.Combine(stage, "README_KO.md"), ReadResource("Payload.README_KO.md"));

            step = "설치 파일 검증";
            var stagedDll = new FileInfo(Path.Combine(stage, "stellaris_bridge.dll"));
            if (!stagedDll.Exists || stagedDll.Length < 1024 * 1024)
                throw new InvalidOperationException("DLL 크기 검증 실패: " + (stagedDll.Exists ? stagedDll.Length : 0) + " bytes");

            step = "새 버전 설치";
            Directory.Move(stage, target);

            step = "최종 설치 검증";
            using var verifyDoc = JsonDocument.Parse(File.ReadAllBytes(Path.Combine(target, "stl-plugin.json")));
            var installedVersion = verifyDoc.RootElement.GetProperty("version").GetString() ?? "unknown";
            var dllInfo = new FileInfo(Path.Combine(target, "stellaris_bridge.dll"));
            if (installedVersion != Version || !dllInfo.Exists || dllInfo.Length < 1024 * 1024)
                throw new InvalidOperationException("최종 검증 실패: version=" + installedVersion + ", dll_bytes=" + (dllInfo.Exists ? dllInfo.Length : 0));

            MessageBox.Show("Player Empire Automation " + installedVersion + " 설치 및 파일 검증 완료.\n\n설치 경로:\n" + target + "\n\nDLL 크기: " + dllInfo.Length.ToString("N0") + " bytes\n이 모드의 확인된 폴더만 교체했습니다. 다른 플러그인과 세이브는 변경하지 않았습니다.",
                "Player Empire Automation 설치 완료", MessageBoxButtons.OK, MessageBoxIcon.Information);
        }
        catch (Exception ex)
        {
            var detail = "중단 단계: " + step + "\n";
            if (!string.IsNullOrWhiteSpace(activePath)) detail += "대상 경로: " + activePath + "\n";
            detail += "\n" + ex.GetType().Name + ": " + ex.Message;
            MessageBox.Show("설치하지 못했습니다.\n\n" + detail, "설치 오류", MessageBoxButtons.OK, MessageBoxIcon.Error);
        }
    }

    private static void DeleteKnownFolder(string path, bool allowMissingManifest)
    {
        if (!Directory.Exists(path)) return;
        if (!allowMissingManifest)
        {
            var manifest = Path.Combine(path, "stl-plugin.json");
            if (!File.Exists(manifest))
                throw new InvalidOperationException("모드 소유권을 확인할 수 없어 삭제하지 않았습니다: " + path);
            using var doc = JsonDocument.Parse(File.ReadAllBytes(manifest));
            if (!doc.RootElement.TryGetProperty("id", out var id) || id.GetString() != PluginId)
                throw new InvalidOperationException("다른 플러그인 폴더이므로 삭제하지 않았습니다: " + path);
        }

        foreach (var file in Directory.EnumerateFiles(path, "*", SearchOption.AllDirectories))
            File.SetAttributes(file, FileAttributes.Normal);
        foreach (var dir in Directory.EnumerateDirectories(path, "*", SearchOption.AllDirectories))
            File.SetAttributes(dir, FileAttributes.Directory);
        File.SetAttributes(path, FileAttributes.Directory);
        Directory.Delete(path, recursive: true);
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