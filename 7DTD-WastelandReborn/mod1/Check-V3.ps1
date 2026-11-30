# Wasteland Reborn - V3 compatibility check. Run on the PC that has the game:
#   powershell -ExecutionPolicy Bypass -File Check-V3.ps1 -Game "C:\...\7 Days To Die"
# It reads the game's own Data\Config plus every installed mod, then checks that
# every name WastelandReborn references really exists. Run it BEFORE launching.
param([string]$Game = "", [string]$Mod = "WastelandReborn")
$ErrorActionPreference = "Stop"
if (-not $Game) {
  foreach ($c in @("C:\Program Files (x86)\Steam\steamapps\common\7 Days To Die","D:\SteamLibrary\steamapps\common\7 Days To Die","E:\SteamLibrary\steamapps\common\7 Days To Die")) { if (Test-Path $c) { $Game = $c; break } }
}
if (-not (Test-Path "$Game\Data\Config")) { Write-Host "Game folder not found. Pass -Game `"<path to 7 Days To Die>`"" -ForegroundColor Red; exit 2 }
$modDir = Get-ChildItem "$Game\Mods" -Directory | Where-Object { $_.Name -eq $Mod } | Select-Object -First 1
if (-not $modDir) { $modDir = Get-Item (Join-Path (Split-Path -Parent $PSScriptRoot) "Mods\$Mod") -ErrorAction SilentlyContinue }
if (-not $modDir) { Write-Host "Mod '$Mod' not found in $Game\Mods" -ForegroundColor Red; exit 2 }

$defined = New-Object 'System.Collections.Generic.HashSet[string]'
$effects = New-Object 'System.Collections.Generic.HashSet[string]'
$sources = @(Get-ChildItem "$Game\Data\Config" -Filter *.xml) + @(Get-ChildItem "$Game\Mods" -Recurse -Filter *.xml | Where-Object { $_.FullName -like "*\Config\*" })
foreach ($f in $sources) {
  $t = [IO.File]::ReadAllText($f.FullName)
  foreach ($m in [regex]::Matches($t, '<(item|block|buff|entity_class|lootcontainer|lootgroup|shape)\s+name="([^"]+)"')) { [void]$defined.Add($m.Groups[2].Value) }
  if ($f.DirectoryName -like "*Data\Config") { foreach ($m in [regex]::Matches($t, '<passive_effect\s+name="([^"]+)"')) { [void]$effects.Add($m.Groups[1].Value) } }
}
# loot groups/containers defined by the vanilla V3 format may use other tags; accept any name="" in loot.xml too
$loot = Join-Path $Game "Data\Config\loot.xml"
if (Test-Path $loot) { foreach ($m in [regex]::Matches([IO.File]::ReadAllText($loot), 'name="([^"]+)"')) { [void]$defined.Add($m.Groups[1].Value) } }

$problems = @()
$skipGroups = "ZombiesAll","ZombiesNight","ZombiesWasteland","ZombiesWastelandNight","ZombiesBurntForest","SnowZombies"
foreach ($f in Get-ChildItem "$($modDir.FullName)\Config" -Filter *.xml) {
  $t = [IO.File]::ReadAllText($f.FullName)
  $refs = @()
  $refs += [regex]::Matches($t, '<property name="(Extends|Magazine_items|LootDropEntityClass|ToBlock|Item|Next|DowngradeBlock)" value="([^"]+)"') | ForEach-Object { $_.Groups[2].Value }
  $refs += [regex]::Matches($t, 'extends="([^"]+)"') | ForEach-Object { $_.Groups[1].Value }
  $refs += [regex]::Matches($t, '<(ingredient|drop)\s+[^>]*name="([^"]+)"') | ForEach-Object { $_.Groups[2].Value }
  $refs += [regex]::Matches($t, '<recipe name="([^"]+)"') | ForEach-Object { $_.Groups[1].Value }
  $refs += [regex]::Matches($t, '(craft_area|craft_tool)="([^"]+)"') | ForEach-Object { $_.Groups[2].Value }
  $refs += [regex]::Matches($t, '<item name="([^"]+)" count=') | ForEach-Object { $_.Groups[1].Value }
  $refs += [regex]::Matches($t, '<resource blockname="([^"]+)"') | ForEach-Object { $_.Groups[1].Value }
  $refs += [regex]::Matches($t, 'Create_item" value="([^"]+)"') | ForEach-Object { $_.Groups[1].Value -split "," }
  $refs += [regex]::Matches($t, '(Add|Remove)Buff"[^>]*buff="([^"]+)"') | ForEach-Object { $_.Groups[2].Value }
  foreach ($r in ($refs | Sort-Object -Unique)) { if ($r -and -not $defined.Contains($r)) { $problems += "$($f.Name): '$r' does not exist in V3 or any installed mod" } }
  if ($effects.Count -gt 0) {
    foreach ($m in [regex]::Matches($t, '<passive_effect\s+name="([^"]+)"')) { if (-not $effects.Contains($m.Groups[1].Value)) { $problems += "$($f.Name): passive_effect '$($m.Groups[1].Value)' is not used anywhere in vanilla V3 (may be invalid)" } }
  }
  foreach ($m in [regex]::Matches($t, '<property name="([^"]*\.[^"]*)"')) { $problems += "$($f.Name): dotted property name '$($m.Groups[1].Value)' is rejected by V3" }
}
$problems = $problems | Sort-Object -Unique
if ($problems) {
  Write-Host "FAIL - $($problems.Count) problem(s). Fix these BEFORE launching (replace each name with the closest vanilla V3 name):" -ForegroundColor Red
  $problems | ForEach-Object { Write-Host "  $_" -ForegroundColor Yellow }
  exit 1
}
Write-Host "PASS - every name WastelandReborn uses exists in your V3 game. Safe to launch." -ForegroundColor Green
