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
    write("blocks.xml", "\n".join(bl + ["</configs>"]))

    lt = ["<configs>", "<!-- Bounty tokens and trophies on the WastelandReborn infected -->"]
    for g, items in TOKEN_DROPS.items():
        lt.append(f"<append xpath=\"/lootcontainers/lootgroup[@name='{g}']\">\n" +
                  "\n".join(f'  <item name="{i}" count="{c}" prob="{p}"/>' for i, c, p in items) + "\n</append>")
    write("loot.xml", "\n".join(lt + ["</configs>"]))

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
