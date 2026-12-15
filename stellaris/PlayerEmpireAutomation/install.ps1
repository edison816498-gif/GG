$ErrorActionPreference = "Stop"
$pluginId = "player-empire-automation"
$pluginRoot = Join-Path ([Environment]::GetFolderPath("MyDocuments")) "Paradox Interactive\Stellaris\plugins"
$backupRoot = Join-Path ([Environment]::GetFolderPath("MyDocuments")) "Paradox Interactive\Stellaris\plugin-backups"
$sourceRoot = $PSScriptRoot
$manifestSource = Join-Path $sourceRoot "stl-plugin.json"
$dllSource = Join-Path $sourceRoot "stellaris_bridge.dll"
if (!(Test-Path $manifestSource) -or !(Test-Path $dllSource)) { throw "이 설치 파일 폴더에 stl-plugin.json 또는 DLL이 없습니다." }
if (!(Test-Path $pluginRoot)) { New-Item -ItemType Directory -Force $pluginRoot | Out-Null }
$stamp = Get-Date -Format "yyyyMMdd_HHmmss"
$matches = @()
Get-ChildItem $pluginRoot -Filter "stl-plugin.json" -File -Recurse -ErrorAction SilentlyContinue | ForEach-Object {
  try { $m = Get-Content $_.FullName -Raw | ConvertFrom-Json; if ($m.id -eq $pluginId) { $matches += $_.Directory.FullName } } catch {}
}
$matches = $matches | Sort-Object -Unique
if (!(Test-Path $backupRoot)) { New-Item -ItemType Directory -Force $backupRoot | Out-Null }
foreach ($old in $matches) {
  $leaf = Split-Path $old -Leaf
  $dest = Join-Path $backupRoot ($stamp + "_" + $leaf)
  Move-Item -LiteralPath $old -Destination $dest
  Write-Host "기존 Player Empire Automation 백업: $dest"
}
$target = Join-Path $pluginRoot "PlayerEmpireAutomation"
if (Test-Path $target) {
  $targetManifest = Join-Path $target "stl-plugin.json"
  $owned = $false
  if (Test-Path $targetManifest) { try { $owned = ((Get-Content $targetManifest -Raw | ConvertFrom-Json).id -eq $pluginId) } catch {} }
  if (!$owned) { throw "대상 폴더가 존재하지만 이 모드 소유임을 확인할 수 없어 중단했습니다: $target" }
  $dest = Join-Path $backupRoot ($stamp + "_PlayerEmpireAutomation_target")
  Move-Item -LiteralPath $target -Destination $dest
}
New-Item -ItemType Directory -Force $target | Out-Null
Copy-Item $manifestSource (Join-Path $target "stl-plugin.json") -Force
Copy-Item $dllSource (Join-Path $target "stellaris_bridge.dll") -Force
$readme = Join-Path $sourceRoot "README_KO.md"
if (Test-Path $readme) { Copy-Item $readme (Join-Path $target "README_KO.md") -Force }
Write-Host "설치 완료. 다른 플러그인과 세이브는 변경하지 않았습니다."
Write-Host "플러그인 경로: $target"
