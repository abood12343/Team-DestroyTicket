# Wasteland Reborn - one-click installer for every mod in this folder.
# Put this script inside "mod1" (next to the .zip files) and double-click INSTALL.bat.
$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$log  = Join-Path $here "install-report.txt"
"Wasteland Reborn installer - $(Get-Date)" | Out-File $log -Encoding utf8
function Say($m, $c = "White") { Write-Host $m -ForegroundColor $c; $m | Out-File $log -Append -Encoding utf8 }

# 1) Find the game folder (all Steam libraries)
$steam = (Get-ItemProperty "HKCU:\Software\Valve\Steam" -ErrorAction SilentlyContinue).SteamPath
$libs = @()
if ($steam) {
  $libs += $steam
  $vdf = Join-Path $steam "steamapps\libraryfolders.vdf"
  if (Test-Path $vdf) { $libs += (Select-String -Path $vdf -Pattern '"path"\s+"([^"]+)"' -AllMatches).Matches | ForEach-Object { $_.Groups[1].Value -replace '\\\\','\' } }
}
$libs += "C:\Program Files (x86)\Steam","C:\Program Files\Steam","D:\SteamLibrary","E:\SteamLibrary","D:\Steam","E:\Steam"
$game = $libs | ForEach-Object { Join-Path $_ "steamapps\common\7 Days To Die" } | Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $game) {
  Add-Type -AssemblyName System.Windows.Forms
  $dlg = New-Object System.Windows.Forms.FolderBrowserDialog
  $dlg.Description = "Select your '7 Days To Die' game folder"
  if ($dlg.ShowDialog() -ne "OK") { Say "Game folder not selected. Nothing installed." Red; exit 1 }
  $game = $dlg.SelectedPath
}
$modsDir = Join-Path $game "Mods"
New-Item -ItemType Directory -Force $modsDir | Out-Null
Say "Game: $game"

# 2) Extract every zip to a staging folder
$stage = Join-Path $env:TEMP ("wr_stage_" + [guid]::NewGuid())
New-Item -ItemType Directory $stage | Out-Null
Get-ChildItem $here -Filter *.zip | ForEach-Object {
  Say "Extracting $($_.Name) ..."
  Expand-Archive -Path $_.FullName -DestinationPath (Join-Path $stage $_.BaseName) -Force
}
# also pick up mods already unzipped inside this folder (e.g. WastelandReborn)
Get-ChildItem $here -Directory | ForEach-Object { Copy-Item $_.FullName (Join-Path $stage $_.Name) -Recurse -Force }

# 3) Every folder that directly holds ModInfo.xml is one mod (fixes double-nested zips)
$mods = Get-ChildItem $stage -Recurse -Filter ModInfo.xml | ForEach-Object { $_.Directory }
if (-not $mods) { Say "No mods found (no ModInfo.xml in any zip)." Red; exit 1 }

# 4) Conflict scan: same mod twice, DLL mods, and the same item/block/buff defined by two mods
$defs = @{}; $dllMods = @(); $names = @{}
foreach ($m in $mods) {
  $n = $m.Name
  if ($names.ContainsKey($n)) { Say "DUPLICATE MOD: '$n' appears twice - only one copy will be installed." Yellow }
  $names[$n] = $m
  if (Get-ChildItem $m.FullName -Recurse -Filter *.dll -ErrorAction SilentlyContinue) { $dllMods += $n }
  Get-ChildItem (Join-Path $m.FullName "Config") -Filter *.xml -ErrorAction SilentlyContinue | ForEach-Object {
    $txt = Get-Content $_.FullName -Raw
    foreach ($mt in [regex]::Matches($txt, '<(item|block|buff|entity_class)\s+name="([^"]+)"[^>/]*>')) {
      $key = "$($mt.Groups[1].Value):$($mt.Groups[2].Value)"
      if ($defs.ContainsKey($key) -and $defs[$key] -ne $n) { Say "CONFLICT: $key defined by both '$($defs[$key])' and '$n'" Yellow } else { $defs[$key] = $n }
    }
  }
}

# 5) Install (back up any older copy first)
$backup = Join-Path $game ("Mods_backup_" + (Get-Date -Format yyyyMMdd_HHmmss))
foreach ($n in $names.Keys) {
  $dest = Join-Path $modsDir $n
  if (Test-Path $dest) { New-Item -ItemType Directory -Force $backup | Out-Null; Move-Item $dest (Join-Path $backup $n) }
  Copy-Item $names[$n].FullName $dest -Recurse
  Say "Installed: $n" Green
}
Remove-Item $stage -Recurse -Force

Say ""
Say "Installed $($names.Count) mods into $modsDir" Green
if ($dllMods) { Say "These mods contain code (DLL) - start the game with EAC OFF (Steam launch option or the launcher's 'EAC' checkbox): $($dllMods -join ', ')" Yellow }
Say "Start a NEW world so new ores and world changes generate."
Say "Full report saved to: $log"
