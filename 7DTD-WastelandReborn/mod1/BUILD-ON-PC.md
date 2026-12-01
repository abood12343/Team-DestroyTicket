# Wasteland Reborn — features to build on the player's PC (V3 formats)

These four features use files whose V3 format must be copied from the installed game.
Build them as a NEW modlet `Mods\WastelandReborn_Progression` (ModInfo.xml + Config\*.xml),
so it can be disabled on its own if anything goes wrong.

## Rules (do not skip)
1. Before writing each file, open the vanilla file in `7 Days To Die\Data\Config` and copy its exact
   structure (element names, attributes, nesting). Use XPath `<append>` like the other modlets.
2. Every passive_effect, buff, item, quest objective type and challenge objective type you use must
   already appear in the vanilla files. If one doesn't exist, pick the closest vanilla one.
3. No property names with dots (V3 rejects them).
4. When finished, run `Check-V3.ps1 -Mod WastelandReborn_Progression` and `Check-V3.ps1 -Mod WastelandReborn`
   until both print PASS. Then launch and read the newest log in `%APPDATA%\7DaysToDie\logs`.
   If there is ANY `ERR` or `EXC` line from loading progression/quests/challenges/gamestages,
   fix it or move the modlet to `Mods_disabled`.

## 1. Skill tree "Wasteland Mastery" (progression.xml)
Add a new attribute/skill group (follow how vanilla defines one, e.g. the Fortitude or Intellect tree)
named `attWastelandMastery` with 4 perks, 5 levels each, 1 skill point per level, unlocked at player
level 1 / 10 / 20 / 35 / 50 for levels 1–5:

| Perk | Per level |
|---|---|
| `perkWRGeologist` | +10% `BlockDamage` and +10% `HarvestCount` (tags `oreWoodHarvest`); level 5 also adds `BuffResistance` 1.0 for tag `buffWRPlague` |
| `perkWRRancher` | +20% `HarvestCount` (tags `cropHarvest`). This boosts pens, bee boxes, fish traps and crops |
| `perkWRAngler` | +1 `HarvestCount` base_add (tags `fishHarvest`) |
| `perkWREngineer` | −10% crafting time for workbench and chemistry station (use whatever passive vanilla uses for crafting speed, e.g. in Advanced Engineering) |

Localization (english): name "Wasteland Mastery"; perk names "Geologist", "Rancher", "Angler", "Engineer",
with one line describing each level.

## 2. Trader quests (quests.xml)
Copy the structure of a vanilla fetch/kill quest. Add 6 quests offered by all traders, tier 2–5:

| Quest | Objective | Reward |
|---|---|---|
| "Fresh Catch" | Fetch 10 `foodRawFish` | 1 `toolFishingRodProSchematic` + 300 Dukes |
| "Ranch Hand" | Fetch 12 `foodEgg` and 4 `foodMilkJar` | 6 `resourceFeedPellets` + 250 Dukes |
| "Copper Rush" | Fetch 40 `resourceCopperOre` | 1 `meleeWpnTitaniumWarhammerSchematic` |
| "Gold Fever" | Fetch 3 `resourceGoldRefined` | 1 `gunHandgunGoldenRevolver` |
| "Frost Hunt" | Kill 5 `zombieFrostRevenant` | 1 `meleeWpnFrostbiteAxeSchematic` + 4 `medicalWarmingTonic` |
| "Slay the Behemoth" | Kill 1 `zombieBehemoth` | 1 `gunAetheriumLanceSchematic` + 2 `resourceAetheriumCrystal` |

## 3. Challenges (challenges.xml, the Y menu)
Add a challenge group "Wasteland Reborn" with 8 challenges, using vanilla objective types
(harvest/gather/craft/kill):
mine 50 Copper Ore · catch 20 Raw Fish · capture an animal (gather 1 `farmCoopHungry`) · craft a Solar Cell ·
craft a Titanium Ingot · kill 10 Husk Sprinters · gather 1 Golden Koi · kill The Behemoth.
Reward each with XP like vanilla challenges.

## 4. Blood Moon escalation (gamestages.xml / entitygroups.xml)
Find the horde groups vanilla uses for blood moons. Add the mod's infected by gamestage:
- GS 50+: `zombieHuskSprinter` 0.3, `zombieAshWalker` 0.2
- GS 100+: add `zombieFrostRevenant` 0.2, `zombiePlagueBloater` 0.2, `zombieBroodSpider` 0.2
- GS 200+: add `zombieIronclad` 0.15, `zombieVoidWight` 0.15
- GS 300+: add `zombieBehemoth` 0.02 (max 1 per horde)

## 5. Night vision for "Owl Eye Tonic" (Arsenal perk soda)
The buff `buffWRPerkOwlEye` (in `Mods\WastelandReborn_Arsenal\Config\buffs.xml`) must give real night vision.
1. Search the vanilla `Data\Config` (items.xml, item_modifiers.xml, buffs.xml) for how night-vision goggles /
   the helmet night-vision mod turn night vision on in V3 (a buff, a cvar, or a screen effect).
2. If it's XML-driven, add the same trigger to `buffWRPerkOwlEye` (on buff start / remove on buff end).
3. If it's only code-driven, add a tiny Harmony patch in the WRCode project that enables the game's own
   night-vision screen effect while the player has `buffWRPerkOwlEye`, and disables it when the buff ends.
4. Test at night: drink, see clearly, wait or remove the buff, vision returns to normal. No log errors.
