# Wasteland Reborn — a 7 Days to Die overhaul

An XML-only overhaul modlet for **7 Days to Die V1.x / V2.x**. It needs no DLL, so it
runs with EAC on and works on dedicated servers (install it on server **and** clients).

## Install
1. Copy `Mods/WastelandReborn` into your game's `Mods` folder
   (`…/steamapps/common/7 Days To Die/Mods/`). Create the folder if it doesn't exist.
2. Optional: also copy `Mods/WastelandReborn_Hardcore` for the harder ruleset.
3. **Start a new world.** New ores are placed when the world is generated, so existing
   worlds won't get them (everything else works on existing saves).

## The progression — five tiers, no shortcuts
| Tier | Material | Where it comes from | Refined at | Gate |
|---|---|---|---|---|
| T0 | Scrap, wood, fibre | Everywhere | Backpack | — |
| T1 | **Copper** → Copper Wire | Copper veins in pine forest / burnt forest / desert | Workbench | Known |
| T2 | Iron & steel | Vanilla | Vanilla | Vanilla perks |
| T3 | **Titanium** → Titanium Ingot | Snow & desert veins, Frost Revenants, Deep Miners | Chemistry Station (ore + coal + acid) | Schematics from Ironclads / Deep Miners |
| T4 | **Voidsteel** | Void shards (wasteland, burnt forest, Void Wights) + titanium + mutagen | Chemistry Station | Voidsteel Schematic (Void Wights only) |
| T5 | **Aetherium** | Very rare wasteland crystals + **The Behemoth** | Workbench (Aetherium Core) | Behemoth-only schematics |

T3+ recipes stay locked until you **read the schematic**, and those schematics drop
only from the new infected. To get better gear you have to go and hunt specific
enemies in dangerous biomes.

## New infected (9)
| Name | Based on | Threat |
|---|---|---|
| Ash Walker | Radiated Moe | Sets you on fire |
| Frost Revenant | Radiated Soldier | Frostbite: heavy slow |
| Plague Bloater | Radiated Fat Cop | Plague Sickness: drains stamina & health for 5 min |
| Ironclad Juggernaut | Feral Soldier | 4× HP, 35 armour, dazes |
| Husk Sprinter | Feral Nurse | +45 % speed, lacerates |
| Void Wight | Radiated Wight | Void Drain, drops void shards |
| Brood Crawler | Radiated Spider | Plague |
| Deep Miner | Utility Worker | Dazes, drops ore |
| **The Behemoth** (boss) | Radiated Fat Hawaiian | 15× HP, 50 armour, wasteland nights only. Guaranteed Aetherium and end-game schematics |

Each one has its own loot table, and that's the only place the advanced schematics come from.

## New weapons & tools (16)
Fishing Rod, Titanium Fishing Rod, Capture Net, Titanium Pickaxe, Harpoon Spear (also fishes),
Copper Flanged Mace, Titanium Warhammer (daze), Frostbite Axe (freeze), Tesla Gauntlet (shock),
Voidsteel Katana (lifesteal + bleed), Copper Frame Revolver, Dragonbreath Shotgun (ignite),
Titanium Marksman Rifle, Titanium Composite Bow, Void Ripper MG (armour piercing + bleed),
**Aetherium Lance** (burn + shock, uses Aetherium Cells). New ammo: Dragonbreath Shell, Aetherium Cell.

## Fishing
1. Craft a **Fishing Rod** (backpack) and **Fish Bait** (rotting flesh + corn).
2. Craft a **Chum Pile** and place it in or next to water.
3. Hit the chum pile with the rod (or the Harpoon Spear). Each hit can catch **Raw Fish**
   and fish bones. Rare catches: the **Golden Koi**, and a **Waterlogged Pouch**
   (sunken treasure) when the pile breaks.
4. Passive option: a **Fish Trap** (workbench). Bait it with a claw hammer, then collect fish later.

## Taming & ranching
1. Craft a **Capture Net**.
2. Knock down a **chicken, rabbit, boar or doe**, then *harvest* the body with the net.
   You get its pen as a placeable block: Chicken Coop, Rabbit Hutch, Boar Pen or Dairy Doe Pen.
3. Place the pen. It starts as **Needs Feed**. Carry 2 **Animal Feed** and hit the pen with a
   claw hammer or nail gun to feed it, the same way you upgrade a block.
4. After 45–90 in-game minutes it's **Ready**. Press **E** to collect, then feed it again.

| Pen | Produces |
|---|---|
| Chicken Coop | Eggs, feathers |
| Rabbit Hutch | Meat, leather |
| Boar Pen | Lots of meat, animal fat |
| Dairy Doe Pen | **Milk** (new) |
| Bee Box (needs a Queen Bee) | Honey, fed with chrysanthemums |

## New food (12) & medicine (3)
Raw Fish, Golden Koi, Grilled Fish, Fisherman's Stew, Wasteland Sushi, Fish and Chips,
**Golden Koi Feast**, Jar of Milk, Aged Cheese, Egg Custard, Farmhouse Breakfast, Smoked Fish.
Cooked meals give buffs on top of normal nutrition: Omega Boost, Focused, Well Fed, Comfort,
Farmhouse Strength, Legendary Feast.
Medicine: Plague Antitoxin, Warming Tonic, Aetherium Serum.

## Geology expansion — 15 more ores
| Ore | Biomes | Refines into (station) | Used for |
|---|---|---|---|
| Cassiterite (Tin) | pine, burnt forest | Tin Ingot (workbench) | Bronze |
| Sphalerite (Zinc) | burnt forest, desert | Zinc Ingot (workbench) | Brass → mechanical parts |
| Pentlandite (Nickel) | snow, pine | Nickel Ingot (chem) | Stainless steel |
| Argentite (Silver) | desert, snow | Silver Bar (chem) | Solar panel kits |
| Gold Vein | desert, wasteland | Gold Bar (chem) | Mint 250 Dukes per bar, Golden Desert Eagle |
| Quartz | desert, snow | Silicon Wafer (chem) | Solar panel kits |
| Spodumene (Lithium) | snow | Lithium Cell (chem) | Car batteries, solar bank, Atomic Battery |
| Cobaltite (Cobalt) | wasteland, burnt forest | Cobalt Ingot (chem) | Batteries |
| Wolframite (Tungsten) | snow, wasteland | Tungsten Carbide (chem) | Tungsten Pickaxe, Atomic Battery |
| Chromite (Chromium) | burnt forest, pine | Chromium Ingot (chem) | Stainless steel |
| Native Platinum | wasteland | Platinum Catalyst (chem) | Uranium enrichment |
| Pitchblende (Uranium) | wasteland | Uranium Fuel Rod (chem) | **Burns you while held.** Atomic Battery |
| Sulfur | burnt forest, desert | Sulfur Powder (workbench) | 2nd gunpowder recipe |
| Monazite (Rare Earth) | pine, desert | Neodymium Magnet (chem) | Electrical parts, solar bank |
| Meteoric Iron | wasteland, snow (very rare) | Meteoric Steel (workbench) | Meteoric Blade |

**Alloys:** Bronze, Brass, Stainless Steel. **Solar & power (now craftable):** Solar Panel Kit → **Solar Cell**,
**Solar Bank**, **Car Battery**, and the end-game **Atomic Battery** (powers the Atomic Warhammer).
**New tools:** Bronze Pickaxe, Tungsten Carbide Pickaxe, Golden Desert Eagle, Meteoric Blade, Atomic Warhammer.

## Before every launch: run the V3 check
`Check-V3.ps1` compares every name the mod uses with your installed game's `Data\Config` and all other mods:
```
powershell -ExecutionPolicy Bypass -File Check-V3.ps1 -Game "C:\...\steamapps\common\7 Days To Die"
```
PASS = safe to launch. FAIL lists each name to replace. One wrong name breaks `items.xml` for **every** mod
(missing loot tables → you fall through the world), so never skip this.

## Expansion 2
- **Armour sets** (workbench): Lead-Lined (cancels uranium radiation and resists plague), Tungsten Plate
  (heavy damage resistance, slower), Meteoric (bonus damage and lifesteal). Helmet, chest, gloves, boots.
- **New crops**: Wheat, Rice, Cotton, Coffee, Chili. Seeds drop from infected; craft more seeds from 5 crops.
  Flour → Bread · Chili Stew (frostbite immunity) · Fish Rice Bowl · Cotton → Cloth · Coffee beans → Coffee.
  Sushi now uses real rice.
- **Built on the PC** (see `mod1/BUILD-ON-PC.md`): Wasteland Mastery skill tree, 6 trader quests,
  8 challenges, Blood Moon escalation.

## Expansion 3: survival realism and the Field Guide
- **Wasteland Field Guide**: 9 free books (1 plant fibre each, craft from the backpack). Open the item info to read.
  I Getting Started · II Ores · III Metals & Power · IV Weapons · V Tools & Armour · VI Ranching, Fishing & Farming ·
  VII Cooking · VIII Medicine & Conditions · IX The New Infected. Generated from the mod's data, so it always matches.
- **Expedition rations**: Smoked Jerky, Pemmican, Canned Fish (brass tins), Survivor Trail Mix.
- **Field medicine**: Combat Stimulant (90 s speed and stamina), Herbal Poultice (heals and stops bleeding).

## Arsenal add-on (`WastelandReborn_Arsenal`): everything is earned
- **Bounty tokens**: Bronze from common Wasteland infected, Silver from Ironclads, Void Wights and Frost Revenants,
  Gold from the Behemoth. Exchange 10 Bronze = 1 Silver, 5 Silver = 1 Gold.
- **Gems** (rare drops from rare ore veins): Ruby, Sapphire, Emerald, Diamond.
- **Charms** (1 hour): Ruby Heart (+40 HP), Sapphire Focus (reload), Emerald Fortune (harvest), Diamond Bulwark (armour).
- **Elixirs**: Berserker Brew, Iron Skin, Miner's Brew, Night Hunter, and **Phoenix Serum** (from a Behemoth Heart).
- **Caches** bought with tokens: Hunter's, Veteran's, Legend's.
- **8 legendaries**, each needs a **Legendary Core** (Gold token + Aetherium + Diamond + Aetherium Core):
  Sunforge Blade, Stormcaller, Frostfang, Dragon's Roar, Titan Fist, Plague Reaper, Behemoth Crusher,
  Prospector's Diamond Pick.
- **Perk Sodas** (chemistry station, 40 min each): Quickhands Cola (reload), Sprinter's Fizz (speed), Owl Eye Tonic
  (night vision), Titan Brew (strength), Ironhide Lager (toughness), Second Wind Soda (regen), Endless Lungs
  (stamina), Packrat Pop (carry), Deadeye Draught (marksman).
- **5 Bosses**, each drops a trophy, and **you choose one** of three things to make from it (weapon, armour or 2-hour relic):
  | Boss (where) | Trophy | Weapon / Armour / Relic |
  |---|---|---|
  | The Frost Queen (snow, night) | Frost Queen's Crown | Winter's Embrace spear / Crown helmet (frost immune) / Heart of Winter |
  | Inferno Colossus (burnt forest) | Molten Core | Magma Maul / Inferno Plate (fire immune) / Ember Soul |
  | The Void Stalker (wasteland, night) | Eye of the Void | Void Scythe (lifesteal) / Void Shroud (speed) / Void Step |
  | Plague Matriarch (night) | Plague Gland | Matriarch's Sting bow / Gas Mask (plague and radiation immune) / Plagueborn |
  | The Iron Warlord (wasteland) | Warlord's Warplate | Warlord's Thunder MG / Warplate (+25 armour) / Unbreakable |
  Test spawn: `spawnentity 0 zombieBossFrostQueen` (Inferno, VoidStalker, Matriarch, Warlord).
- **Mystery Box**: dropped by every boss (and 3% of Ironclads and Void Wights). Place and open: 2 rolls,
  Common 62% · Rare 25% · Epic 10% · **Mythic 3%**. Mythic gear exists only in boxes:
  Tempest Aegis (blue storm aura, blasts attackers), Phoenix Mantle (fire aura, chance of rebirth regen),
  Glacier Bulwark (freezes attackers), Thornweave Harness (attackers bleed), Shadowstep Cloak (speed burst on kill),
  Tempest Blade, Starfall rifle, Earthshaker hammer.
- **Field Guide X: The Arsenal** explains it all in-game.

## Hardcore Rules (optional modlet)
Infected get +25 % HP and +20 % damage. The player gets −15 % stamina regeneration.

## Known limits
- **New 3D models:** new content reuses vanilla models with recoloured icons.
  Custom meshes need Unity asset bundles made in the Unity editor.
  Pens and the bee box use the mushroom-crop model as a placeholder.
- **New towns / POIs:** prefabs are binary files built in the in-game Prefab Editor,
  so they can't be written as XML. The new ores, enemies and loot still change how
  existing towns and biomes play.
- **Cows:** the game has no cow model, so the Dairy Doe Pen is the milk source.
- **Untested in-game.** The mod was built and statically validated without a copy of the game.
  The first load may log XPath warnings for vanilla names that differ between game versions
  (spawn group names especially). Check `output_log` and adjust the name in `tools/build.py`.

## Editing the mod
All content is data in `tools/build.py`. Edit it, then run:
```
python3 tools/build.py      # regenerates Mods/WastelandReborn/Config/*
python3 tools/validate.py   # XML well-formedness + every referenced name exists + localization coverage
```

## Testing checklist (first launch)
- [ ] Game loads, no red XML errors in the console (F1)
- [ ] `cm` (creative menu): search "Titanium", "Chum", "Coop"
- [ ] `spawnentity`: spawn `zombieBehemoth`, `zombieFrostRevenant`; check that on-hit buffs apply
- [ ] Place a chum pile in water, hit it with the rod → fish
- [ ] Kill a chicken, harvest it with the Capture Net → Chicken Coop (Needs Feed) → feed → wait → collect eggs
- [ ] New world: dig in snow / wasteland and find titanium and void veins
