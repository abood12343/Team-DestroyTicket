#!/usr/bin/env python3
"""
Wasteland Reborn: ARSENAL add-on (separate modlet, needs WastelandReborn).

Everything here is EARNED: bounty tokens from the infected, gems from rare ore
veins, and expensive crafting. Nothing is a simple recipe from common materials.

    python3 tools/build_arsenal.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build as B  # reuse helpers: prop, pe, on_hit_buff, effect_group

ROOT = B.ROOT
MOD = os.path.join(ROOT, "Mods", "WastelandReborn_Arsenal")
CFG = os.path.join(MOD, "Config")
LOC = []
pe, prop, hit, eg = B.pe, B.prop, B.on_hit_buff, B.effect_group


def loc(k, v):
    LOC.append((k, v))


# ---------------------------------------------------------------------------
# 1. BOUNTY TOKENS: proof of kills, dropped by the infected (the "mission" currency)
# ---------------------------------------------------------------------------
TOKENS = [
    ("wrBountyBronze", "Bronze Bounty Token", "205,127,50",
     "Proof of a kill. Dropped by Wasteland infected. Trade 10 for a Silver token, or spend them on Hunter's Caches."),
    ("wrBountySilver", "Silver Bounty Token", "200,200,215",
     "Proof of a dangerous kill. Dropped by Ironclads, Void Wights and Frost Revenants. 5 make a Gold token."),
    ("wrBountyGold", "Gold Bounty Token", "255,200,40",
     "Proof of a legendary kill. Dropped by the Behemoth. Required for every legendary weapon."),
]
# which base loot group gets which token (name, count, prob)
TOKEN_DROPS = {
    "wrLootCommonGroup": [("wrBountyBronze", "1,2", 0.5)],
    "wrLootAshGroup": [("wrBountyBronze", "1,3", 0.6)],
    "wrLootPlagueGroup": [("wrBountyBronze", "1,3", 0.6)],
    "wrLootMinerGroup": [("wrBountyBronze", "1,3", 0.6)],
    "wrLootFrostGroup": [("wrBountySilver", "1", 0.35), ("wrBountyBronze", "2,4", 0.6)],
    "wrLootIroncladGroup": [("wrBountySilver", "1,2", 0.5)],
    "wrLootVoidGroup": [("wrBountySilver", "1,2", 0.6)],
    "wrLootBossGroup": [("wrBountyGold", "2,3", 1.0), ("wrBehemothHeart", "1", 1.0)],
}

# ---------------------------------------------------------------------------
# 2. GEMS: rare extra drops from the rare ore veins
# ---------------------------------------------------------------------------
GEMS = [
    ("wrGemRuby", "Ruby", "220,30,60", ["terrOreGold", "terrOreChromium"], 0.06,
     "A deep red gem. Cut into Ruby Heart charms and legendary fire weapons."),
    ("wrGemSapphire", "Sapphire", "40,80,230", ["terrOreCobalt", "terrOreQuartz"], 0.06,
     "A blue gem. Cut into Sapphire Focus charms and storm weapons."),
    ("wrGemEmerald", "Emerald", "40,200,90", ["terrOreRareEarth", "terrOreCopper"], 0.05,
     "A green gem. Cut into Emerald Fortune charms."),
    ("wrGemDiamond", "Diamond", "230,250,255", ["terrOreTungsten", "terrOreMeteorite", "terrOreAetherium"], 0.04,
     "The hardest gem. Cut into Diamond Bulwark charms and legendary tools."),
]

# ---------------------------------------------------------------------------
# 3. TROPHIES & special materials
# ---------------------------------------------------------------------------
SPECIALS = [
    ("wrBehemothHeart", "resourceRockSmall", "resourceMutagenSample", "180,20,40", 5, 3000, "Behemoth Heart",
     "Still beating. Dropped by the Behemoth. Needed for the Behemoth Crusher and the Phoenix Serum."),
    ("wrLegendaryCore", "resourceElectricParts", "resourceElectricParts", "255,170,30", 10, 1500, "Legendary Core",
     "Gold bounty token, aetherium and a cut diamond fused into one core. Every legendary weapon needs one."),
]

# ---------------------------------------------------------------------------
# 4. BUFFS for charms, elixirs and legendaries
# ---------------------------------------------------------------------------
BUFFS = [
    ("buffWRCharmRuby", "Ruby Heart", "+40 maximum health and slow regeneration.", "ui_game_symbol_heal", "220,30,60", 3600,
     [pe("HealthMax", "base_add", "40"), pe("HealthChangeOT", "base_add", "0.2")]),
    ("buffWRCharmSapphire", "Sapphire Focus", "Much faster reloading.", "ui_game_symbol_perception", "40,80,230", 3600,
     [pe("ReloadSpeedMultiplier", "perc_add", "0.3")]),
    ("buffWRCharmEmerald", "Emerald Fortune", "+30% ore, wood and crop harvest.", "ui_game_symbol_resource", "40,200,90", 3600,
     [pe("HarvestCount", "perc_add", "0.3", "oreWoodHarvest"), pe("HarvestCount", "perc_add", "0.3", "cropHarvest")]),
    ("buffWRCharmDiamond", "Diamond Bulwark", "Strong damage resistance.", "ui_game_symbol_armor_iron", "230,250,255", 3600,
     [pe("PhysicalDamageResist", "base_add", "20")]),
    ("buffWRBerserk", "Berserk", "+40% damage dealt, but you take more damage.", "ui_game_symbol_fist", "200,0,0", 300,
     [pe("EntityDamage", "perc_add", "0.4"), pe("PhysicalDamageResist", "base_add", "-15")]),
    ("buffWRIronSkin", "Iron Skin", "+15 damage resistance, slightly slower.", "ui_game_symbol_armor_iron", "150,150,160", 600,
     [pe("PhysicalDamageResist", "base_add", "15"), pe("RunSpeed", "perc_add", "-0.1")]),
    ("buffWRMinersBrew", "Miner's Brew", "+40% mining speed.", "ui_game_symbol_resource", "200,160,60", 900,
     [pe("BlockDamage", "perc_add", "0.4")]),
    ("buffWRNightHunter", "Night Hunter", "Faster running and much faster stamina regeneration.", "ui_game_symbol_agility", "90,60,160", 600,
     [pe("RunSpeed", "perc_add", "0.15"), pe("StaminaChangeOT", "perc_add", "0.5")]),
    ("buffWRPhoenix", "Phoenix Blood", "Massive regeneration, resistance and damage for 2 minutes.", "ui_game_symbol_fire", "255,120,0", 120,
     [pe("HealthChangeOT", "base_add", "5"), pe("PhysicalDamageResist", "base_add", "30"), pe("EntityDamage", "perc_add", "0.3")]),
]

# consumables: name, base, icon, tint, english, desc, buff, cures
CONSUMABLES = [
    ("wrCharmRuby", "drugAntibiotics", "resourceCrushedSand", "220,30,60", "Ruby Heart Charm",
     "Crush and inhale the charm dust: +40 max health for one hour.", "buffWRCharmRuby", []),
    ("wrCharmSapphire", "drugAntibiotics", "resourceCrushedSand", "40,80,230", "Sapphire Focus Charm",
     "+30% reload speed for one hour.", "buffWRCharmSapphire", []),
    ("wrCharmEmerald", "drugAntibiotics", "resourceCrushedSand", "40,200,90", "Emerald Fortune Charm",
     "+30% ore, wood and crop harvest for one hour.", "buffWRCharmEmerald", []),
    ("wrCharmDiamond", "drugAntibiotics", "resourceCrushedSand", "230,250,255", "Diamond Bulwark Charm",
     "+20 damage resistance for one hour.", "buffWRCharmDiamond", []),
    ("wrElixirBerserk", "drugAntibiotics", "drinkJarCoffee", "200,0,0", "Berserker Brew",
     "+40% damage for 5 minutes, but you take more damage. For boss fights.", "buffWRBerserk", []),
    ("wrElixirIronSkin", "drugAntibiotics", "drinkJarCoffee", "150,150,160", "Iron Skin Elixir",
     "+15 damage resistance for 10 minutes.", "buffWRIronSkin", []),
    ("wrElixirMiner", "drugAntibiotics", "drinkJarCoffee", "200,160,60", "Miner's Brew",
     "+40% mining speed for 15 minutes.", "buffWRMinersBrew", []),
    ("wrElixirNightHunter", "drugAntibiotics", "drinkJarCoffee", "90,60,160", "Night Hunter Tonic",
     "Run faster and recover stamina quickly for 10 minutes. Made for blood moon nights.", "buffWRNightHunter", []),
    ("wrSerumPhoenix", "drugAntibiotics", "drugAntibiotics", "255,120,0", "Phoenix Serum",
     "Brewed from a Behemoth Heart. Two minutes of near-invincibility. Cures plague, frostbite and bleeding.",
     "buffWRPhoenix", ["buffWRPlague", "buffWRFrozen", "buffWRBleed"]),
]

# ---------------------------------------------------------------------------
# 5. LEGENDARY WEAPONS & TOOLS (gold tokens + legendary core + rare materials)
# ---------------------------------------------------------------------------
LEGENDARIES = [
    ("wrLegendSunforge", "meleeWpnBladeT3Machete", "255,140,0", "Sunforge Blade",
     "Legendary. A blade with a burning aetherium edge. Huge damage; most hits set the target ablaze.",
     [pe("EntityDamage", "perc_add", "1.5"), hit("buffWRIgnited", 60)]),
    ("wrLegendStormcaller", "gunRifleT3SniperRifle", "60,140,255", "Stormcaller",
     "Legendary rifle. Every shot crackles with lightning: heavy damage and frequent electrocution.",
     [pe("EntityDamage", "perc_add", "1.2"), hit("buffWRShocked", 70)]),
    ("wrLegendFrostfang", "gunBowT3CompoundBow", "140,220,255", "Frostfang",
     "Legendary bow. Arrows freeze whatever they hit.",
     [pe("EntityDamage", "perc_add", "1.0"), hit("buffWRFrozen", 70)]),
    ("wrLegendDragonsRoar", "gunShotgunT2PumpShotgun", "255,60,20", "Dragon's Roar",
     "Legendary shotgun. Every hit burns.",
     [pe("EntityDamage", "perc_add", "0.8"), hit("buffWRIgnited", 100)]),
    ("wrLegendTitanFist", "meleeWpnKnucklesT3SteelKnuckles", "255,200,40", "Titan Fist",
     "Legendary gauntlets. Punches that daze and electrocute.",
     [pe("EntityDamage", "perc_add", "1.2"), hit("buffWRDazed", 60), hit("buffWRShocked", 30)]),
    ("wrLegendReaper", "meleeToolAxeT2SteelAxe", "90,0,30", "Plague Reaper",
     "Legendary axe. Opens deep wounds and staggers. Heals you on hit.",
     [pe("EntityDamage", "perc_add", "1.0"), hit("buffWRBleed", 70), hit("buffWRDazed", 30), hit("buffWRLifeLeech", 40, "self")]),
    ("wrLegendBehemothCrusher", "meleeWpnSledgeT3SteelSledgehammer", "180,20,40", "Behemoth Crusher",
     "The ultimate hammer, built around a Behemoth's heart. Enormous damage; nearly every blow dazes.",
     [pe("EntityDamage", "perc_add", "2.0"), hit("buffWRDazed", 80), hit("buffWRBleed", 40)]),
    ("wrLegendProspector", "meleeToolPickT2SteelPickaxe", "230,250,255", "Prospector's Diamond Pick",
     "Legendary pickaxe with diamond teeth. Mines three times faster and yields far more ore.",
     [pe("BlockDamage", "perc_add", "2.0"), pe("HarvestCount", "perc_add", "0.6", "oreWoodHarvest")]),
]

# ---------------------------------------------------------------------------
# 6. CACHES: spend tokens on supply bundles (fixed contents)
# ---------------------------------------------------------------------------
CACHES = [
    ("wrCacheHunter", "Hunter's Cache", "205,127,50", "A supply crate for bounty hunters: ammo, a first aid kit and jerky.",
     "ammo762mmBulletAP,ammoShotgunShell,medicalFirstAidKit,foodJerky", "30,20,1,3"),
    ("wrCacheVeteran", "Veteran's Cache", "200,200,215", "Rare materials for veterans: titanium, voidsteel and a gem.",
     "resourceWRTitaniumIngot,resourceVoidsteel,wrGemSapphire", "6,2,1"),
    ("wrCacheLegend", "Legend's Cache", "255,200,40", "A legend's reward: aetherium, a diamond and a Phoenix Serum.",
     "resourceAetheriumCrystal,wrGemDiamond,wrSerumPhoenix", "2,1,1"),
]

# ---------------------------------------------------------------------------
# 7. RECIPES: all valuable or costly
# ---------------------------------------------------------------------------
RECIPES = [
    # token exchange
    ("wrBountySilver", 1, "workbench", 5, None, [("wrBountyBronze", 10)]),
    ("wrBountyGold", 1, "workbench", 5, None, [("wrBountySilver", 5)]),
    # caches
    ("wrCacheHunter", 1, "workbench", 10, None, [("wrBountyBronze", 5)]),
    ("wrCacheVeteran", 1, "workbench", 10, None, [("wrBountySilver", 3)]),
    ("wrCacheLegend", 1, "workbench", 10, None, [("wrBountyGold", 1), ("wrBountySilver", 2)]),
    # charms (gem + gold + silver)
    ("wrCharmRuby", 1, "workbench", 60, None, [("wrGemRuby", 1), ("resourceGoldRefined", 1), ("wrBountyBronze", 3)]),
    ("wrCharmSapphire", 1, "workbench", 60, None, [("wrGemSapphire", 1), ("resourceSilverRefined", 2), ("wrBountyBronze", 3)]),
    ("wrCharmEmerald", 1, "workbench", 60, None, [("wrGemEmerald", 1), ("resourceGoldRefined", 1), ("wrBountyBronze", 3)]),
    ("wrCharmDiamond", 1, "workbench", 90, None, [("wrGemDiamond", 1), ("resourcePlatinumRefined", 1), ("wrBountySilver", 1)]),
    # elixirs (chemistry station, mutagen + new metals)
    ("wrElixirBerserk", 1, "chemistryStation", 60, None, [("resourceMutagenSample", 2), ("foodCropChili", 3), ("wrBountyBronze", 2)]),
    ("wrElixirIronSkin", 1, "chemistryStation", 60, None, [("resourceMutagenSample", 1), ("resourceTungstenRefined", 1), ("wrBountyBronze", 2)]),
    ("wrElixirMiner", 1, "chemistryStation", 45, None, [("resourceSulfurRefined", 2), ("foodCropCoffeeBean", 2), ("resourceCobaltRefined", 1)]),
    ("wrElixirNightHunter", 1, "chemistryStation", 45, None, [("foodCropCoffeeBean", 3), ("resourceLithiumRefined", 1), ("wrBountyBronze", 2)]),
    ("wrSerumPhoenix", 1, "chemistryStation", 300, None, [("wrBehemothHeart", 1), ("resourceAetheriumCrystal", 1), ("medicalFirstAidKit", 2)]),
    # legendary core
    ("wrLegendaryCore", 1, "workbench", 300, None, [("wrBountyGold", 1), ("resourceAetheriumCrystal", 1), ("wrGemDiamond", 1), ("resourceAetheriumCore", 1)]),
    # legendaries
    ("wrLegendSunforge", 1, "workbench", 600, None, [("wrLegendaryCore", 1), ("wrGemRuby", 3), ("resourceMeteoriteRefined", 8), ("resourceVoidsteel", 6)]),
    ("wrLegendStormcaller", 1, "workbench", 600, None, [("wrLegendaryCore", 1), ("wrGemSapphire", 3), ("resourceWRTitaniumIngot", 15), ("resourceSilverRefined", 6)]),
    ("wrLegendFrostfang", 1, "workbench", 600, None, [("wrLegendaryCore", 1), ("wrGemSapphire", 2), ("resourceWRTitaniumIngot", 10), ("resourceCobaltRefined", 4)]),
    ("wrLegendDragonsRoar", 1, "workbench", 600, None, [("wrLegendaryCore", 1), ("wrGemRuby", 2), ("resourceStainlessSteel", 12), ("resourceSulfurRefined", 10)]),
    ("wrLegendTitanFist", 1, "workbench", 600, None, [("wrLegendaryCore", 1), ("wrGemEmerald", 2), ("resourceTungstenRefined", 6), ("resourceCopperWire", 12)]),
    ("wrLegendReaper", 1, "workbench", 600, None, [("wrLegendaryCore", 1), ("wrGemEmerald", 2), ("resourceVoidsteel", 8), ("resourceMutagenSample", 10)]),
    ("wrLegendBehemothCrusher", 1, "workbench", 900, None, [("wrLegendaryCore", 2), ("wrBehemothHeart", 1), ("resourceTungstenRefined", 12), ("wrGemDiamond", 2)]),
    ("wrLegendProspector", 1, "workbench", 600, None, [("wrLegendaryCore", 1), ("wrGemDiamond", 3), ("resourceTungstenRefined", 8), ("resourceStainlessSteel", 6)]),
]


# ---------------------------------------------------------------------------
# 8. PERK SODAS: brewed drinks, each grants one perk for 40 minutes (2400 s)
#    Original names; brewed at the chemistry station; gated by bounty tokens.
# ---------------------------------------------------------------------------
PERK_SODAS = [
    # id, english, tint, desc, effects, ingredients
    ("Quickhands", "Quickhands Cola", "60,200,90", "Reload 50% faster.",
     [pe("ReloadSpeedMultiplier", "perc_add", "0.5")],
     [("drinkJarBoiledWater", 1), ("foodCropCoffeeBean", 2), ("resourceSilverRefined", 1), ("wrBountyBronze", 3)]),
    ("Sprinter", "Sprinter's Fizz", "80,180,255", "Walk 20% and run 25% faster.",
     [pe("WalkSpeed", "perc_add", "0.2"), pe("RunSpeed", "perc_add", "0.25")],
     [("drinkJarBoiledWater", 1), ("foodCropChili", 2), ("resourceLithiumRefined", 1), ("wrBountyBronze", 3)]),
    ("OwlEye", "Owl Eye Tonic", "120,255,120", "Night vision: see in the dark. Also slightly faster reload.",
     [pe("ReloadSpeedMultiplier", "perc_add", "0.05")],
     [("drinkJarBoiledWater", 1), ("resourceQuartzRefined", 1), ("wrGemEmerald", 1), ("wrBountyBronze", 3)]),
    ("Titan", "Titan Brew", "200,60,40", "Strength: +30% damage dealt and +25% mining and chopping power.",
     [pe("EntityDamage", "perc_add", "0.3"), pe("BlockDamage", "perc_add", "0.25")],
     [("drinkJarBoiledWater", 1), ("resourceMutagenSample", 1), ("resourceTungstenRefined", 1), ("wrBountySilver", 1)]),
    ("Ironhide", "Ironhide Lager", "170,120,60", "Toughness: +60 max health and +10 damage resistance.",
     [pe("HealthMax", "base_add", "60"), pe("PhysicalDamageResist", "base_add", "10")],
     [("drinkJarBoiledWater", 1), ("foodHoney", 1), ("resourceStainlessSteel", 2), ("wrBountySilver", 1)]),
    ("SecondWind", "Second Wind Soda", "255,120,160", "Regeneration: you constantly heal (+1 health per second).",
     [pe("HealthChangeOT", "base_add", "1")],
     [("drinkJarBoiledWater", 1), ("foodHoney", 2), ("medicalWRPoultice", 1), ("wrBountyBronze", 4)]),
    ("Endless", "Endless Lungs", "120,220,255", "Stamina regenerates twice as fast.",
     [pe("StaminaChangeOT", "perc_add", "1.0")],
     [("drinkJarBoiledWater", 1), ("foodCropCoffeeBean", 2), ("resourceCobaltRefined", 1), ("wrBountyBronze", 3)]),
    ("Packrat", "Packrat Pop", "180,140,90", "Carry more: +6 carry capacity before you become encumbered.",
     [pe("CarryCapacity", "base_add", "6")],
     [("drinkJarBoiledWater", 1), ("resourceLeather", 4), ("resourceBrassIngot", 1), ("wrBountyBronze", 3)]),
    ("Deadeye", "Deadeye Draught", "255,220,80", "Marksman: +15% damage and 15% faster reload.",
     [pe("EntityDamage", "perc_add", "0.15"), pe("ReloadSpeedMultiplier", "perc_add", "0.15")],
     [("drinkJarBoiledWater", 1), ("wrGemSapphire", 1), ("resourceSilverRefined", 1), ("wrBountySilver", 1)]),
]
for (k, en, tint, d, effs, ings) in PERK_SODAS:
    buff = f"buffWRPerk{k}"
    BUFFS.append((buff, en, d, "ui_game_symbol_drink", tint, 2400, effs))
    CONSUMABLES.append((f"wrPerk{k}", "drinkJarBoiledWater", "drinkJarCoffee", tint, en,
                        f"PERK SODA (40 min): {d} Brewed at a chemistry station.", buff, []))
    RECIPES.append((f"wrPerk{k}", 1, "chemistryStation", 60, None, ings))

# ---------------------------------------------------------------------------
# 9. BOSSES: five new bosses, each drops a unique trophy.
#    Every trophy can become ONE of three things - the player chooses:
#    a weapon, an armour piece, or a relic (2-hour super-buff).
# ---------------------------------------------------------------------------
BOSSES = [
    # key, boss name, base entity, hp+, dmg+, xp, on-hit, spawn groups, trophy, trophy name, tint, lore
    ("FrostQueen", "The Frost Queen", "zombieSoldierRadiated", 10.0, 1.0, 9000, [hit("buffWRFrozen", 90)],
     ["SnowZombies"], "wrTrophyFrostCrown", "Frost Queen's Crown", "160,230,255",
     "A crown of black ice. Its cold never fades."),
    ("Inferno", "Inferno Colossus", "zombieFatCopRadiated", 12.0, 1.2, 10000, [hit("buffWRIgnited", 90)],
     ["ZombiesBurntForest"], "wrTrophyMoltenCore", "Molten Core", "255,100,20",
     "The burning heart of the Colossus. Still too hot to hold without gloves."),
    ("VoidStalker", "The Void Stalker", "zombieWightRadiated", 8.0, 1.5, 11000, [hit("buffWRVoidDrain", 90), hit("buffWRBleed", 50)],
     ["ZombiesWastelandNight"], "wrTrophyVoidEye", "Eye of the Void", "120,40,200",
     "It still looks at you."),
    ("Matriarch", "Plague Matriarch", "zombieSpiderRadiated", 9.0, 1.0, 9000, [hit("buffWRPlague", 100)],
     ["ZombiesNight"], "wrTrophyPlagueGland", "Matriarch's Plague Gland", "120,255,60",
     "Pulsing with concentrated plague. Handle with care."),
    ("Warlord", "The Iron Warlord", "zombieSoldierFeral", 14.0, 1.3, 12000, [hit("buffWRDazed", 80)],
     ["ZombiesWasteland"], "wrTrophyWarplate", "Warlord's Warplate", "150,150,165",
     "Plate torn from the Warlord's chest. Nothing has ever pierced it."),
]
BOSS_DESCS = {
    "FrostQueen": "Boss of the snow at night. Every hit freezes. Drops the Frost Queen's Crown.",
    "Inferno": "Boss of the burnt forest. Every hit burns. Drops the Molten Core.",
    "VoidStalker": "Boss of the wasteland night. Drains and lacerates. Drops the Eye of the Void.",
    "Matriarch": "A giant radiated crawler that spreads plague. Drops the Plague Gland.",
    "Warlord": "An armoured giant of the wasteland. Dazes with every blow. Drops the Warlord's Warplate.",
}
# three choices per trophy: (kind, item id, base, english, desc, effects, extra ingredients)
BOSS_CHOICES = {
    "FrostQueen": [
        ("weapon", "wrBossWinterSpear", "meleeWpnSpearT1IronSpear", "Winter's Embrace", "A spear of living ice. Every hit freezes; huge damage.",
         [pe("EntityDamage", "perc_add", "1.6"), hit("buffWRFrozen", 90)], [("resourceWRTitaniumIngot", 10), ("wrBountySilver", 2)]),
        ("armor", "wrBossFrostCrownHelm", "armorRaiderHelmet", "Crown of the Frost Queen", "Helmet. +12 armour, immune to frostbite.",
         [pe("PhysicalDamageResist", "base_add", "12"), pe("BuffResistance", "base_add", "1", "buffWRFrozen")], [("resourceStainlessSteel", 8), ("wrBountySilver", 2)]),
        ("relic", "wrRelicFrost", None, "Relic: Heart of Winter", "2 hours: you are immune to frostbite and every hit you land can freeze.",
         [pe("BuffResistance", "base_add", "1", "buffWRFrozen"), pe("EntityDamage", "perc_add", "0.2")], [("wrGemSapphire", 1)]),
    ],
    "Inferno": [
        ("weapon", "wrBossMagmaHammer", "meleeWpnSledgeT3SteelSledgehammer", "Magma Maul", "A hammer with a molten head. Burns everything; enormous damage.",
         [pe("EntityDamage", "perc_add", "1.8"), hit("buffWRIgnited", 100), hit("buffWRDazed", 40)], [("resourceTungstenRefined", 8), ("wrBountySilver", 2)]),
        ("armor", "wrBossInfernoChest", "armorRaiderOutfit", "Inferno Plate", "Chest armour. +15 armour and immune to burning.",
         [pe("PhysicalDamageResist", "base_add", "15"), pe("BuffResistance", "base_add", "1", "buffWRIgnited")], [("resourceStainlessSteel", 10), ("wrBountySilver", 2)]),
        ("relic", "wrRelicInferno", None, "Relic: Ember Soul", "2 hours: immune to fire, +30% damage.",
         [pe("BuffResistance", "base_add", "1", "buffWRIgnited"), pe("EntityDamage", "perc_add", "0.3")], [("wrGemRuby", 1)]),
    ],
    "VoidStalker": [
        ("weapon", "wrBossVoidScythe", "meleeToolAxeT2SteelAxe", "Void Scythe", "Reaps life: bleed, void drain on the target, and you heal on every hit.",
         [pe("EntityDamage", "perc_add", "1.5"), hit("buffWRBleed", 80), hit("buffWRLifeLeech", 60, "self")], [("resourceVoidsteel", 8), ("wrBountySilver", 2)]),
        ("armor", "wrBossVoidCloak", "armorAssassinOutfit", "Void Shroud", "Chest armour. +8 armour, faster movement, immune to void drain.",
         [pe("PhysicalDamageResist", "base_add", "8"), pe("RunSpeed", "perc_add", "0.12"), pe("BuffResistance", "base_add", "1", "buffWRVoidDrain")],
         [("resourceVoidsteel", 6), ("wrBountySilver", 2)]),
        ("relic", "wrRelicVoid", None, "Relic: Void Step", "2 hours: +25% movement speed and stamina never runs low.",
         [pe("RunSpeed", "perc_add", "0.25"), pe("WalkSpeed", "perc_add", "0.25"), pe("StaminaChangeOT", "perc_add", "1.5")], [("wrGemDiamond", 1)]),
    ],
    "Matriarch": [
        ("weapon", "wrBossVenomBow", "gunBowT3CompoundBow", "Matriarch's Sting", "A bow strung with spider silk. Arrows poison with plague and lacerate.",
         [pe("EntityDamage", "perc_add", "1.3"), hit("buffWRPlague", 100), hit("buffWRBleed", 60)], [("resourceWRTitaniumIngot", 8), ("wrBountySilver", 2)]),
        ("armor", "wrBossHazmatMask", "armorMinerHelmet", "Matriarch's Gas Mask", "Helmet. +8 armour, immune to plague, cancels uranium radiation.",
         [pe("PhysicalDamageResist", "base_add", "8"), pe("BuffResistance", "base_add", "1", "buffWRPlague"), pe("HealthChangeOT", "base_add", "1")],
         [("resourceStainlessSteel", 6), ("wrBountySilver", 2)]),
        ("relic", "wrRelicPlague", None, "Relic: Plagueborn", "2 hours: immune to plague and bleeding, regenerate health.",
         [pe("BuffResistance", "base_add", "1", "buffWRPlague"), pe("BuffResistance", "base_add", "1", "buffWRBleed"), pe("HealthChangeOT", "base_add", "1.5")],
         [("wrGemEmerald", 1)]),
    ],
    "Warlord": [
        ("weapon", "wrBossWarlordCannon", "gunMGT3M60", "Warlord's Thunder", "A heavy machine gun that hits like a truck and dazes.",
         [pe("EntityDamage", "perc_add", "1.0"), hit("buffWRDazed", 50)], [("resourceTungstenRefined", 10), ("wrBountySilver", 3)]),
        ("armor", "wrBossWarplateChest", "armorRaiderOutfit", "Warlord's Warplate", "Chest armour. +25 armour - the strongest chest piece in the game - but slower.",
         [pe("PhysicalDamageResist", "base_add", "25"), pe("RunSpeed", "perc_add", "-0.08")], [("resourceTungstenRefined", 6), ("wrBountySilver", 3)]),
        ("relic", "wrRelicWarlord", None, "Relic: Unbreakable", "2 hours: +30 armour and +80 max health.",
         [pe("PhysicalDamageResist", "base_add", "30"), pe("HealthMax", "base_add", "80")], [("wrGemDiamond", 1)]),
    ],
}

BOSS_GUIDE = ["THE BOSSES (each drops a trophy; choose ONE thing to make from it at a workbench)"]
for (k, bname, base, hp, dmg, xp, onhit, groups, trophy, tname, tint, lore) in BOSSES:
    SPECIALS.append((trophy, "resourceRockSmall", "resourceMutagenSample", tint, 10, 5000, tname,
                     lore + " Make ONE of: " + " / ".join(c[3] for c in BOSS_CHOICES[k]) + "."))
    BOSS_GUIDE.append(f"- {bname}: {BOSS_DESCS[k]} Trophy makes: " + "; ".join(f"{c[0]} = {c[3]}" for c in BOSS_CHOICES[k]))
    for (kind, iid, ibase, en, d, effs, extra) in BOSS_CHOICES[k]:
        ings = [(trophy, 1)] + extra
        if kind == "relic":
            BUFFS.append(("buff" + iid[0].upper() + iid[1:], en, d, "ui_game_symbol_medical", tint, 7200, effs))
            CONSUMABLES.append((iid, "drugAntibiotics", "resourceMutagenSample", tint, en, d, "buff" + iid[0].upper() + iid[1:], []))
            RECIPES.append((iid, 1, "chemistryStation", 120, None, ings))
        else:
            LEGENDARIES.append((iid, ibase, tint, en, d, effs))
            RECIPES.append((iid, 1, "workbench", 600, None, ings))


def build_bosses():
    out = ["<configs>", '<append xpath="/entity_classes">']
    for (k, bname, base, hp, dmg, xp, onhit, groups, trophy, tname, tint, lore) in BOSSES:
        n = f"zombieBoss{k}"
        out.append("\n".join([f'  <entity_class name="EntityLootContainer_{n}" extends="EntityLootContainerStrong">',
                               prop("LootListAlive", f"wrLootBoss{k}"), prop("LootListOnDeath", f"wrLootBoss{k}"), "  </entity_class>"]))
        out.append("\n".join([f'  <entity_class name="{n}" extends="{base}">', prop("ExperienceGain", xp),
                               prop("LootDropProb", "1"), prop("LootDropEntityClass", f"EntityLootContainer_{n}"),
                               eg("WR Boss", [pe("HealthMax", "perc_add", hp), pe("EntityDamage", "perc_add", dmg),
                                              pe("PhysicalDamageResist", "base_add", "40")] + onhit), "  </entity_class>"]))
        loc(n, bname); loc(n + "Desc", BOSS_DESCS[k])
    out += ["</append>", "</configs>"]
    write("entityclasses.xml", "\n".join(out))
    eg_out = ["<configs>", "<!-- rare boss spawns; a missing group name only logs a warning -->"]
    for (k, bname, base, hp, dmg, xp, onhit, groups, *_r) in BOSSES:
        for g in groups:
            eg_out.append(f"<csv xpath=\"/entitygroups/entitygroup[@name='{g}']/text()\" delim=\"\\n\" op=\"add\">\nzombieBoss{k}, 0.015\n</csv>")
    write("entitygroups.xml", "\n".join(eg_out + ["</configs>"]))

# ---------------------------------------------------------------------------
# 10. MYSTERY BOX: dropped by bosses (and rarely by elites). Place it and open it:
#     2 rolls, each roll picks a rarity tier, then an item from that tier.
#     Common 62% | Rare 25% | Epic 10% | Mythic 3%
# ---------------------------------------------------------------------------
def when_hit(buff, chance, target="other"):
    return ('<triggered_effect trigger="onOtherDamagedSelf" action="AddBuff" target="%s" buff="%s">'
            '<requirement name="RandomRoll" seed_type="Random" target="self" min_max="0,100" operation="LTE" value="%d"/>'
            '</triggered_effect>') % (target, buff, chance)


def on_kill(buff):
    return f'<triggered_effect trigger="onSelfKilledOther" action="AddBuff" target="self" buff="{buff}"/>'


def aura(particle):
    # visible aura while equipped (particle names must exist in V3: see BUILD-ON-PC section 6)
    return [f'<triggered_effect trigger="onSelfEquipStart" action="AttachParticleEffectToEntity" particle="{particle}" parent_transform="Hips" local_offset="0,0.2,0"/>',
            f'<triggered_effect trigger="onSelfEquipStop" action="RemoveParticleEffectFromEntity" particle="{particle}"/>']


BUFFS += [
    ("buffWRShadowRush", "Shadow Rush", "A kill fills you with speed.", "ui_game_symbol_agility", "90,60,160", 10,
     [pe("RunSpeed", "perc_add", "0.4"), pe("WalkSpeed", "perc_add", "0.3")]),
]
MYTHICS = [
    # armour (chest pieces)
    ("wrMythicTempestAegis", "armorRaiderOutfit", "80,160,255", "Tempest Aegis",
     "MYTHIC chest armour wrapped in blue storm-fire. +18 armour. ABILITY - Storm Burst: when hit, 35% chance to blast the attacker with wind and lightning (daze + electrocute).",
     [pe("PhysicalDamageResist", "base_add", "18"), when_hit("buffWRDazed", 35), when_hit("buffWRShocked", 35)] + aura("p_electric_shock")),
    ("wrMythicPhoenixMantle", "armorAssassinOutfit", "255,120,0", "Phoenix Mantle",
     "MYTHIC chest armour burning with living fire. +15 armour. ABILITY - Rebirth: when hit, 20% chance to ignite Phoenix Blood (massive regeneration for 2 minutes). Burns attackers.",
     [pe("PhysicalDamageResist", "base_add", "15"), when_hit("buffWRPhoenix", 20, "self"), when_hit("buffWRIgnited", 50)] + aura("p_onFire")),
    ("wrMythicGlacierBulwark", "armorRaiderOutfit", "160,230,255", "Glacier Bulwark",
     "MYTHIC chest armour of eternal ice. +22 armour. ABILITY - Frost Nova: when hit, 40% chance to freeze the attacker solid.",
     [pe("PhysicalDamageResist", "base_add", "22"), when_hit("buffWRFrozen", 40)] + aura("p_electric_shock")),
    ("wrMythicThornweave", "armorMinerOutfit", "60,200,60", "Thornweave Harness",
     "MYTHIC chest armour grown from razor vines. +14 armour. ABILITY - Thorns: when hit, 60% chance the attacker is lacerated.",
     [pe("PhysicalDamageResist", "base_add", "14"), when_hit("buffWRBleed", 60)]),
    ("wrMythicShadowstep", "armorAssassinOutfit", "90,60,160", "Shadowstep Cloak",
     "MYTHIC chest armour of void-silk. +10 armour, +15% run speed. ABILITY - Shadow Rush: every kill gives a burst of speed.",
     [pe("PhysicalDamageResist", "base_add", "10"), pe("RunSpeed", "perc_add", "0.15"), on_kill("buffWRShadowRush")]),
    # weapons
    ("wrMythicTempestBlade", "meleeWpnBladeT3Machete", "80,160,255", "Tempest Blade",
     "MYTHIC blade crackling with blue storm-fire. Enormous damage; hits electrocute and daze.",
     [pe("EntityDamage", "perc_add", "1.8"), hit("buffWRShocked", 60), hit("buffWRDazed", 40)] + aura("p_electric_shock")),
    ("wrMythicStarfall", "gunRifleT3SniperRifle", "255,230,140", "Starfall",
     "MYTHIC rifle that fires fragments of a fallen star. Massive damage; burns and electrocutes.",
     [pe("EntityDamage", "perc_add", "2.0"), hit("buffWRIgnited", 70), hit("buffWRShocked", 50)]),
    ("wrMythicEarthshaker", "meleeWpnSledgeT3SteelSledgehammer", "150,110,70", "Earthshaker",
     "MYTHIC hammer that hits like an earthquake. Nearly every blow dazes; heals you on hit.",
     [pe("EntityDamage", "perc_add", "2.2"), hit("buffWRDazed", 90), hit("buffWRLifeLeech", 40, "self")]),
]
for (n, base, tint, en, d, effs) in MYTHICS:
    LEGENDARIES.append((n, base, tint, en, d, effs))

MYSTERY_TIERS = [
    ("Common", 0.62, [("wrBountyBronze", "3,6"), ("medicalFirstAidKit", "1,2"), ("ammo762mmBulletAP", "20,40"),
                      ("ammoShotgunShell", "15,30"), ("wrElixirBerserk", "1"), ("wrElixirIronSkin", "1"), ("wrElixirMiner", "1"),
                      ("wrElixirNightHunter", "1"), ("wrPerkQuickhands", "1"), ("wrPerkSprinter", "1"), ("wrPerkEndless", "1"),
                      ("wrPerkPackrat", "1"), ("wrPerkSecondWind", "1")]),
    ("Rare", 0.25, [("wrBountySilver", "1,2"), ("wrGemRuby", "1"), ("wrGemSapphire", "1"), ("wrGemEmerald", "1"),
                    ("wrCharmRuby", "1"), ("wrCharmSapphire", "1"), ("wrCharmEmerald", "1"), ("wrCacheVeteran", "1"),
                    ("wrPerkTitan", "1"), ("wrPerkIronhide", "1"), ("wrPerkDeadeye", "1"), ("wrPerkOwlEye", "1")]),
    ("Epic", 0.10, [("wrBountyGold", "1"), ("wrLegendaryCore", "1"), ("wrGemDiamond", "1"), ("wrCharmDiamond", "1"),
                    ("wrSerumPhoenix", "1"), ("wrRelicFrost", "1"), ("wrRelicInferno", "1"), ("wrRelicVoid", "1"),
                    ("wrRelicPlague", "1"), ("wrRelicWarlord", "1"), ("wrCacheLegend", "1")]),
    ("Mythic", 0.03, [(m[0], "1") for m in MYTHICS]),
]
SPECIALS.append(("wrMysteryBoxNote", "resourceRockSmall", "resourceCloth", "255,215,0", 1, 0, "Mystery Box Odds",
                 "Mystery Box: place it and open it. 2 rolls. Common 62%, Rare 25%, Epic 10%, Mythic 3%. "
                 "Mythic items (Tempest Aegis, Phoenix Mantle, Glacier Bulwark, Thornweave, Shadowstep, Tempest Blade, Starfall, Earthshaker) "
                 "only come from Mystery Boxes."))
# who drops boxes
TOKEN_DROPS.setdefault("wrLootBossGroup", []).append(("wrMysteryBox", "1", 1.0))
TOKEN_DROPS.setdefault("wrLootIroncladGroup", []).append(("wrMysteryBox", "1", 0.03))
TOKEN_DROPS.setdefault("wrLootVoidGroup", []).append(("wrMysteryBox", "1", 0.03))

# ---------------------------------------------------------------------------
def item(name, extends, icon, tint, extra=(), groups=()):
    return "\n".join([f'  <item name="{name}">', prop("Extends", extends), prop("CustomIcon", icon),
                      prop("CustomIconTint", tint), prop("DescriptionKey", name + "Desc"), prop("CreativeMode", "Player")]
                     + list(extra) + list(groups) + ["  </item>"])


def write(name, body):
    os.makedirs(CFG, exist_ok=True)
    with open(os.path.join(CFG, name), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<!-- Generated by tools/build_arsenal.py -->\n' + body.rstrip() + "\n")
    print("wrote", name)


def main():
    it = ["  <!-- Bounty tokens -->"]
    for (n, en, tint, d) in TOKENS:
        it.append(item(n, "resourceRockSmall", "casinoCoin", tint, [prop("Stacknumber", 500), prop("EconomicValue", 50)]))
        loc(n, en); loc(n + "Desc", d)
    it.append("  <!-- Gems -->")
    for (n, en, tint, blocks, p, d) in GEMS:
        it.append(item(n, "resourceRockSmall", "resourceCrushedSand", tint, [prop("Stacknumber", 100), prop("EconomicValue", 400)]))
        loc(n, en); loc(n + "Desc", d)
    it.append("  <!-- Trophies & cores -->")
    for (n, ext, icon, tint, stack, val, en, d) in SPECIALS:
        it.append(item(n, ext, icon, tint, [prop("Stacknumber", stack), prop("EconomicValue", val)]))
        loc(n, en); loc(n + "Desc", d)
    it.append("  <!-- Charms, elixirs, serums -->")
    for (n, ext, icon, tint, en, d, buff, cures) in CONSUMABLES:
        effs = [f'<triggered_effect trigger="onSelfPrimaryActionEnd" action="AddBuff" buff="{buff}"/>']
        effs += [f'<triggered_effect trigger="onSelfPrimaryActionEnd" action="RemoveBuff" buff="{c}"/>' for c in cures]
        it.append(item(n, ext, icon, tint, [], [eg("WR Arsenal", effs)]))
        loc(n, en); loc(n + "Desc", d)
    it.append("  <!-- Legendary weapons & tools -->")
    for (n, ext, tint, en, d, effs) in LEGENDARIES:
        it.append(item(n, ext, ext, tint, [prop("EconomicValue", 20000)], [eg("WR Legendary", effs)]))
        loc(n, en); loc(n + "Desc", d)
    it.append("  <!-- Caches -->")
    for (n, en, tint, d, items, counts) in CACHES:
        it.append(item(n, "resourceRockSmall", "resourceCloth", tint, [
            prop("Stacknumber", 10),
            '    <property class="Action0">\n      <property name="Class" value="OpenBundle"/>\n'
            '      <property name="Delay" value="0.5"/>\n      <property name="Use_time" value="0"/>\n'
            '      <property name="Sound_start" value="close_garbage"/>\n'
            f'      <property name="Create_item" value="{items}"/>\n      <property name="Create_item_count" value="{counts}"/>\n'
            "    </property>"]))
        loc(n, en); loc(n + "Desc", d)

    # Field Guide X
    guide = ("THE ARSENAL - EARN IT\n"
             "BOUNTY TOKENS: kill Wasteland infected. Bronze from common ones, Silver from Ironclads, Void Wights and Frost Revenants, Gold from the Behemoth. "
             "Exchange 10 Bronze = 1 Silver, 5 Silver = 1 Gold at a workbench.\n"
             "GEMS: rare extra drops when mining Gold, Chromium (Ruby), Cobalt, Quartz (Sapphire), Rare Earth, Copper (Emerald), Tungsten, Meteoric, Aetherium (Diamond).\n\n"
             "CHARMS, ELIXIRS & PERK SODAS\n" + "\n".join(f"- {c[4]}: {c[5]}" for c in CONSUMABLES) +
             "\n\nLEGENDARIES (each needs a Legendary Core: Gold token + Aetherium Crystal + Diamond + Aetherium Core)\n" +
             "\n".join(f"- {l[3]}: {l[4]}" for l in LEGENDARIES) +
             "\n\n" + "\n".join(BOSS_GUIDE) +
             "\n\nMYSTERY BOX (from bosses; rarely Ironclads and Void Wights): place and open for 2 rolls. Common 62%, Rare 25%, Epic 10%, Mythic 3%.\nMYTHICS:\n" +
             "\n".join(f"- {m[3]}: {m[4]}" for m in MYTHICS) +
             "\n\nCACHES\n" + "\n".join(f"- {c[1]}: {c[3]}" for c in CACHES))
    it.append(item("wrGuide10Arsenal", "resourceRockSmall", "resourceCloth", "255,200,40", [prop("Stacknumber", 1)]))
    loc("wrGuide10Arsenal", "Field Guide X: The Arsenal"); loc("wrGuide10ArsenalDesc", guide)
    RECIPES.append(("wrGuide10Arsenal", 1, None, 1, None, [("resourcePlantFibers", 1)]))

    write("items.xml", '<configs>\n<append xpath="/items">\n' + "\n".join(it) + "\n</append>\n</configs>")

    bf = []
    for (n, en, d, icon, color, dur, effs) in BUFFS:
        bf.append("\n".join([f'  <buff name="{n}" name_key="{n}" description_key="{n}Desc" icon="{icon}" icon_color="{color}">',
                             '    <stack_type value="replace"/>', f'    <duration value="{dur}"/>', "    <effect_group>"]
                            + ["      " + e for e in effs] + ["    </effect_group>", "  </buff>"]))
        loc(n, en); loc(n + "Desc", d)
    write("buffs.xml", '<configs>\n<append xpath="/buffs">\n' + "\n".join(bf) + "\n</append>\n</configs>")

    rc = []
    for (res, cnt, area, t, tool, ings) in RECIPES:
        a = f' craft_area="{area}"' if area else ""
        rc.append("\n".join([f'  <recipe name="{res}" count="{cnt}"{a} craft_time="{t}" tags="learnable">']
                            + [f'    <ingredient name="{i}" count="{c}"/>' for i, c in ings] + ["  </recipe>"]))
    write("recipes.xml", '<configs>\n<append xpath="/recipes">\n' + "\n".join(rc) + "\n</append>\n</configs>")

    bl = ["<configs>", "<!-- Gems: extra drops on WastelandReborn ore veins -->"]
    for (n, en, tint, blocks, p, d) in GEMS:
        for b in blocks:
            bl.append(f"<append xpath=\"/blocks/block[@name='{b}']\">\n"
                      f'  <drop event="Harvest" name="{n}" count="1" prob="{p}" tag="oreWoodHarvest"/>\n</append>')
    bl.append('<append xpath="/blocks">\n  <block name="wrMysteryBox">\n'
              + prop("Extends", "cntCardboardBox") + "\n" + prop("CreativeMode", "Player") + "\n"
              + '    <property class="CompositeFeatures">\n      <property class="TEFeatureStorage">\n'
              + '        <property name="LootList" value="wrMysteryBoxLoot"/>\n      </property>\n    </property>\n'
              + prop("CustomIcon", "cntCardboardBox") + "\n" + prop("CustomIconTint", "255,215,0") + "\n"
              + prop("DescriptionKey", "wrMysteryBoxDesc") + "\n" + prop("CanPickup", "false") + "\n  </block>\n</append>")
    loc("wrMysteryBox", "Mystery Box")
    loc("wrMysteryBoxDesc", "Dropped by bosses. Place it and open it for 2 random rolls: Common 62%, Rare 25%, Epic 10%, Mythic 3%. "
        "Mythic armour and weapons exist ONLY in Mystery Boxes.")
    write("blocks.xml", "\n".join(bl + ["</configs>"]))

    lt = ["<configs>", "<!-- Bounty tokens and trophies on the WastelandReborn infected -->"]
    for g, items in TOKEN_DROPS.items():
        lt.append(f"<append xpath=\"/lootcontainers/lootgroup[@name='{g}']\">\n" +
                  "\n".join(f'  <item name="{i}" count="{c}" prob="{p}"/>' for i, c, p in items) + "\n</append>")
    lt.append('<append xpath="/lootcontainers">')
    for (k, bname, base, hp, dmg, xp, onhit, groups, trophy, *_r) in BOSSES:
        lt.append(f'  <lootgroup name="wrLootBoss{k}Group" count="all">\n'
                  f'    <item name="{trophy}" count="1"/>\n    <item name="wrBountyGold" count="1,2"/>\n'
                  f'    <item name="wrBountySilver" count="2,4"/>\n  </lootgroup>')
        lt.append(f'  <lootcontainer name="wrLootBoss{k}" count="1" size="6,3" sound_open="UseActions/open_backpack" '
                  f'sound_close="UseActions/close_backpack" loot_quality_template="qualBaseTemplate">\n'
                  f'    <item group="wrLootBoss{k}Group"/>\n  </lootcontainer>')
    for (tier, w, items) in MYSTERY_TIERS:
        lt.append(f'  <lootgroup name="wrMystery{tier}" count="1">\n' +
                  "\n".join(f'    <item name="{i}" count="{c}"/>' for i, c in items) + "\n  </lootgroup>")
    lt.append('  <lootgroup name="wrMysteryRoll" count="1">\n' +
              "\n".join(f'    <item group="wrMystery{tier}" prob="{w}"/>' for tier, w, _ in MYSTERY_TIERS) + "\n  </lootgroup>")
    lt.append('  <lootcontainer name="wrMysteryBoxLoot" count="2" size="6,3" sound_open="UseActions/open_backpack" '
              'sound_close="UseActions/close_backpack" loot_quality_template="qualBaseTemplate">\n'
              '    <item group="wrMysteryRoll"/>\n  </lootcontainer>')
    lt.append("</append>")
    for (k, *_r) in BOSSES:
        lt.append(f"<append xpath=\"/lootcontainers/lootgroup[@name='wrLootBoss{k}Group']\">\n"
                  '  <item name="wrMysteryBox" count="1"/>\n</append>')
    write("loot.xml", "\n".join(lt + ["</configs>"]))
    build_bosses()

    with open(os.path.join(CFG, "Localization.txt"), "w", encoding="utf-8") as f:
        f.write("Key,File,Type,UsedInMainMenu,NoTranslate,english\n")
        for k, v in LOC:
            v = v.replace('"', '""').replace("\n", "\\n")
            f.write(f'{k},WastelandReborn,Item,,,"{v}"\n')
    print("wrote Localization.txt", len(LOC), "keys")

    with open(os.path.join(MOD, "ModInfo.xml"), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<xml>\n  <Name value="WastelandReborn_Arsenal"/>\n'
                '  <DisplayName value="Wasteland Reborn - Arsenal"/>\n  <Version value="1.0.0"/>\n'
                '  <Description value="Bounty tokens, gems, charms, elixirs, caches and 8 legendary weapons. Requires WastelandReborn."/>\n'
                '  <Author value="Team DestroyTicket"/>\n  <Website value=""/>\n</xml>\n')


if __name__ == "__main__":
    main()
