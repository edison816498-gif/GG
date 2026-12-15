$ErrorActionPreference = "Stop"
$pluginId = "player-empire-automation"
$pluginRoot = Join-Path ([Environment]::GetFolderPath("MyDocuments")) "Paradox Interactive\Stellaris\plugins"
$backupRoot = Join-Path ([Environment]::GetFolderPath("MyDocuments")) "Paradox Interactive\Stellaris\plugin-backups"
if (!(Test-Path $pluginRoot)) { Write-Host "플러그인 폴더가 없습니다."; exit 0 }
if (!(Test-Path $backupRoot)) { New-Item -ItemType Directory -Force $backupRoot | Out-Null }
$stamp = Get-Date -Format "yyyyMMdd_HHmmss"
$found = 0
Get-ChildItem $pluginRoot -Filter "stl-plugin.json" -File -Recurse -ErrorAction SilentlyContinue | ForEach-Object {
  try {
    $m = Get-Content $_.FullName -Raw | ConvertFrom-Json
    if ($m.id -eq $pluginId) {
      $folder = $_.Directory.FullName
      $dest = Join-Path $backupRoot ($stamp + "_" + (Split-Path $folder -Leaf))
      Move-Item -LiteralPath $folder -Destination $dest
      Write-Host "모드 백업 후 제거: $dest"
      $script:found++
    }
  } catch {}
}
if ($found -eq 0) { Write-Host "해당 ID의 Player Empire Automation 플러그인을 찾지 못했습니다." }
else { Write-Host "제거 완료. 다른 플러그인과 세이브는 변경하지 않았습니다." }
