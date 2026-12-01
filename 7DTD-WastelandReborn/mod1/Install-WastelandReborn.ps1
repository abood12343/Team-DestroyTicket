# Safe installer for Wasteland Reborn ONLY.
# - Never touches your other mods.
# - Backs up any older Wasteland Reborn first.
# - Scans every installed mod for conflicts with Wasteland Reborn.
# - Runs the V3 check; if it fails, Wasteland Reborn is NOT left installed.
$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$log = Join-Path $here "wr-install-report.txt"
"Wasteland Reborn safe install - $(Get-Date)" | Out-File $log -Encoding utf8
function Say($m, $c = "White") { Write-Host $m -ForegroundColor $c; $m | Out-File $log -Append -Encoding utf8 }

# --- find the game
$steam = (Get-ItemProperty "HKCU:\Software\Valve\Steam" -ErrorAction SilentlyContinue).SteamPath
$libs = @()
if ($steam) {
  $libs += $steam
  $vdf = Join-Path $steam "steamapps\libraryfolders.vdf"
  if (Test-Path $vdf) { $libs += (Select-String -Path $vdf -Pattern '"path"\s+"([^"]+)"' -AllMatches).Matches | ForEach-Object { $_.Groups[1].Value -replace '\\\\','\' } }
}
$libs += "C:\Program Files (x86)\Steam","D:\SteamLibrary","E:\SteamLibrary"
$game = $libs | ForEach-Object { Join-Path $_ "steamapps\common\7 Days To Die" } | Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $game) { Say "Game folder not found." Red; exit 1 }
$mods = Join-Path $game "Mods"; New-Item -ItemType Directory -Force $mods | Out-Null
$disabled = Join-Path $game "Mods_disabled"
Say "Game: $game"

# --- make sure this package is the fixed build
$cfg = Join-Path $here "WastelandReborn\Config"
$bad = Select-String -Path "$cfg\*.xml" -Pattern 'PlantGrowing\.Next|"StaminaRegen"|foodBoiledEgg' -List
if ($bad) { Say "This package is an OLD broken build of Wasteland Reborn. Download the latest mod1-installer.zip. Nothing installed." Red; exit 1 }

# --- back up and install only our folders
$backup = Join-Path $game ("Mods_backup_WR_" + (Get-Date -Format yyyyMMdd_HHmmss))
foreach ($n in "WastelandReborn","WastelandReborn_Hardcore","WastelandReborn_Arsenal") {
  $src = Join-Path $here $n
  if (-not (Test-Path $src)) { continue }
  $dest = Join-Path $mods $n
  if (Test-Path $dest) { New-Item -ItemType Directory -Force $backup | Out-Null; Move-Item $dest (Join-Path $backup $n) }
  Copy-Item $src $dest -Recurse
  Say "Installed $n" Green
}

# --- conflict scan: anything Wasteland Reborn defines that another installed mod also defines
$ours = @{}
Get-ChildItem (Join-Path $mods "WastelandReborn\Config") -Filter *.xml | ForEach-Object {
  foreach ($m in [regex]::Matches([IO.File]::ReadAllText($_.FullName), '<(item|block|buff|entity_class|lootcontainer|lootgroup)\s+name="([^"]+)"[^>/]*>')) { $ours["$($m.Groups[1].Value):$($m.Groups[2].Value)"] = 1 }
}
$conflicts = 0
Get-ChildItem $mods -Directory | Where-Object { $_.Name -notlike "WastelandReborn*" } | ForEach-Object {
  $other = $_.Name
  Get-ChildItem (Join-Path $_.FullName "Config") -Filter *.xml -ErrorAction SilentlyContinue | ForEach-Object {
    foreach ($m in [regex]::Matches([IO.File]::ReadAllText($_.FullName), '<(item|block|buff|entity_class|lootcontainer|lootgroup)\s+name="([^"]+)"[^>/]*>')) {
      $k = "$($m.Groups[1].Value):$($m.Groups[2].Value)"
      if ($ours.ContainsKey($k)) { Say "CONFLICT: $k is defined by both WastelandReborn and $other" Yellow; $conflicts++ }
    }
  }
}
if ($conflicts -eq 0) { Say "No name conflicts between Wasteland Reborn and your other mods." Green }

# --- V3 check (refuse to leave a mod installed that would break loading)
$check = Join-Path $here "Check-V3.ps1"
$failed = $false
foreach ($m in "WastelandReborn","WastelandReborn_Arsenal") {
  & powershell -NoProfile -ExecutionPolicy Bypass -File $check -Game $game -Mod $m | Tee-Object -FilePath $log -Append
  if ($LASTEXITCODE -ne 0) { $failed = $true }
}
if ($failed) {
  New-Item -ItemType Directory -Force $disabled | Out-Null
  foreach ($n in "WastelandReborn","WastelandReborn_Hardcore","WastelandReborn_Arsenal") { $p = Join-Path $mods $n; if (Test-Path $p) { Move-Item $p (Join-Path $disabled $n) -Force } }
  Say "V3 check FAILED: Wasteland Reborn was moved to Mods_disabled so your game and other mods keep working." Red
  Say "Give wr-install-report.txt to Claude to fix the listed names, then run this installer again." Red
  exit 1
}
if ($conflicts -gt 0) { Say "Installed, but see the CONFLICT lines above. Send this report to Claude before playing." Yellow }
else { Say "ALL GOOD: Wasteland Reborn installed next to your mods with no conflicts. Start a NEW world (EAC off if any mod has DLLs)." Green }
