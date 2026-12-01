#!/usr/bin/env python3
"""
Wasteland Reborn - content generator for 7 Days to Die (V1.x / V2.x XML modlets).

All mod content lives in the DATA section below. Running this script regenerates
every Config/*.xml file and Config/Localization.txt so that item names, recipes,
loot and localization can never drift out of sync.

    python3 tools/build.py

Design rules used throughout:
  * Everything new EXTENDS a vanilla item/block/entity, so it inherits a working
    model, sounds, animations and actions. We only ADD effect groups that use
    additive operations (perc_add / base_add) so stacking with the parent is
    predictable.
  * Nothing requires a C# DLL, so the mod runs on servers with EAC enabled.
"""
import os
from xml.sax.saxutils import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MOD = os.path.join(ROOT, "Mods", "WastelandReborn")
CFG = os.path.join(MOD, "Config")

LOC = []  # (key, english)


def loc(key, text):
    LOC.append((key, text))


def attr(s):
    return escape(str(s), {'"': "&quot;"})


def prop(name, value):
    return f'    <property name="{name}" value="{attr(value)}"/>'


def pe(name, op, value, tags=None):
    t = f' tags="{tags}"' if tags else ""
    return f'<passive_effect name="{name}" operation="{op}" value="{value}"{t}/>'


def on_hit_buff(buff, chance, target="other"):
    return ('<triggered_effect trigger="onSelfAttackedOther" action="AddBuff" target="%s" buff="%s">'
            '<requirement name="RandomRoll" seed_type="Random" target="self" min_max="0,100" operation="LTE" value="%d"/>'
            '</triggered_effect>') % (target, buff, chance)


# ---------------------------------------------------------------------------
# DATA - progression tiers
#   T0 scavenger -> T1 copper -> T2 iron/steel (vanilla) -> T3 titanium
#   -> T4 voidsteel -> T5 aetherium (boss + deepest wasteland only)
# ---------------------------------------------------------------------------

# name, extends, icon, tint, stack, value, english, description
RESOURCES = [
    ("resourceWRCopperOre", "resourceRockSmall", "resourceRockSmall", "200,110,60", 6000, 4,
     "Copper Ore", "Soft reddish ore found in shallow stone of forests and deserts. Refine it into copper wire at a workbench."),
    ("resourceCopperWire", "resourceElectricParts", "resourceElectricParts", "220,120,50", 500, 12,
     "Copper Wire", "Spooled copper wire. A cheaper path to electrical parts and the backbone of tier 1 gear."),
    ("resourceWRTitaniumOre", "resourceRockSmall", "resourceRockSmall", "170,190,210", 6000, 10,
     "Titanium Ore", "Dense silver-blue ore found in snow and desert stone. Refine it at a chemistry station."),
    ("resourceWRTitaniumIngot", "resourceForgedSteel", "resourceForgedSteel", "170,200,230", 500, 60,
     "Titanium Ingot", "Electrolytically refined titanium. Lighter and tougher than steel. Core material of tier 3 gear."),
    ("resourceVoidShard", "resourceRockSmall", "resourceCoal", "90,30,140", 2000, 30,
     "Void Shard", "Black glass that hums faintly. Mined in the wasteland and burnt forest, or torn from Void Wights."),
    ("resourceVoidsteel", "resourceForgedSteel", "resourceForgedSteel", "110,40,170", 250, 180,
     "Voidsteel Alloy", "Titanium fused with void shards. Unnaturally sharp and almost weightless. Core material of tier 4 gear."),
    ("resourceAetheriumCrystal", "resourceRockSmall", "resourceCrushedSand", "80,255,220", 100, 600,
     "Aetherium Crystal", "A glowing crystal that radiates heat and light. Dropped by the Behemoth and found only in the deepest wasteland stone."),
    ("resourceAetheriumCore", "resourceElectricParts", "resourceElectricParts", "60,255,200", 25, 2500,
     "Aetherium Core", "A stabilised power core built around aetherium crystals. Powers end-game technology."),
    ("resourceFishBones", "resourceBone", "resourceBone", "230,230,200", 500, 1,
     "Fish Bones", "Thin brittle bones. Ground into animal feed."),
    ("resourceFishOil", "resourceAnimalFat", "resourceAnimalFat", "230,200,80", 500, 6,
     "Fish Oil", "Rendered fish fat. Used in tonics and dragonbreath shells."),
    ("resourceFeedPellets", "resourceRockSmall", "foodCropCorn", "200,170,90", 500, 3,
     "Animal Feed", "Compressed corn, fish bones and fibre. Tamed animals must be fed before they produce."),
    ("resourceFishBait", "resourceRockSmall", "foodRottingFlesh", "160,90,80", 500, 2,
     "Fish Bait", "Rotting flesh mixed with corn mash. Needed for chum piles and fish traps."),
    ("resourceWRQueenBee", "resourceRockSmall", "foodHoney", "255,200,40", 5, 150,
     "Queen Bee", "A live queen bee in a tiny wire cage. Needed to build a Bee Box. Found in bird nests and sunken treasure."),
    ("resourceMutagenSample", "resourceRockSmall", "drugAntibiotics", "120,255,60", 50, 80,
     "Mutagen Sample", "Glowing tissue taken from mutated infected. Used for serums, antitoxin and voidsteel."),
]

# block, vanilla base, drop item, biomes, probability, english
ORES = [
    ("terrOreCopper", "terrOreLead", "resourceWRCopperOre", ["pine_forest", "burnt_forest", "desert"], 0.006, "Copper Ore Vein"),
    ("terrOreTitanium", "terrOreIron", "resourceWRTitaniumOre", ["snow", "desert"], 0.0035, "Titanium Ore Vein"),
    ("terrOreVoid", "terrOreCoal", "resourceVoidShard", ["wasteland", "burnt_forest"], 0.0018, "Void Shard Deposit"),
    ("terrOreAetherium", "terrOrePotassiumNitrate", "resourceAetheriumCrystal", ["wasteland"], 0.0004, "Aetherium Crystal Cluster"),
]

# name, extends (model + base nutrition), icon, tint, english, desc, extra food, extra water, bonus buff
FOODS = [
    ("foodRawFish", "foodRawMeat", "foodRawMeat", "180,200,230", "Raw Fish",
     "Freshly caught fish. Eating it raw is a gamble with your stomach.", 0, 0, None),
    ("foodGoldenKoi", "foodRawMeat", "foodRawMeat", "255,200,40", "Golden Koi",
     "An extremely rare golden fish. Traders pay a fortune, or cook it into a legendary feast.", 0, 0, None),
    ("foodGrilledFish", "foodGrilledMeat", "foodGrilledMeat", "220,220,240", "Grilled Fish",
     "Simple, clean protein. Small stamina regen bonus.", 0, 5, "buffWRFishOil"),
    ("foodFishStew", "foodMeatStew", "foodMeatStew", "200,220,240", "Fisherman's Stew",
     "Fish, potato and corn simmered for hours. Very filling and hydrating.", 10, 15, "buffWRFishOil"),
    ("foodSushiPlatter", "foodBaconAndEggs", "foodBaconAndEggs", "240,180,170", "Wasteland Sushi",
     "Raw fish over corn rice. Sharpens the senses: faster reload.", 5, 5, "buffWRFocused"),
    ("foodFishAndChips", "foodBakedPotato", "foodBakedPotato", "230,200,120", "Fish and Chips",
     "Fried in animal fat. Comfort food at the end of the world.", 15, 0, "buffWRWellFed"),
    ("foodKoiFeast", "foodMeatStew", "foodMeatStew", "255,210,60", "Golden Koi Feast",
     "A legendary meal. For one hour you regenerate health and resist infection.", 30, 20, "buffWRLegendaryFeast"),
    ("foodMilkJar", "drinkJarBoiledWater", "drinkJarBoiledWater", "255,255,255", "Jar of Milk",
     "Fresh milk from a tamed doe. Hydrating and slightly nourishing.", 5, 0, None),
    ("foodCheeseWheel", "foodBakedPotato", "foodBakedPotato", "250,220,90", "Aged Cheese",
     "Milk aged with salt and patience. Keeps you full for a long time.", 20, -5, "buffWRWellFed"),
    ("foodCustard", "foodBaconAndEggs", "foodBaconAndEggs", "250,230,140", "Egg Custard",
     "Eggs, milk and honey. Restores health over time.", 10, 5, "buffWRComfort"),
    ("foodFarmBreakfast", "foodBaconAndEggs", "foodBaconAndEggs", "255,200,150", "Farmhouse Breakfast",
     "Eggs, meat, cheese and milk. The best start a survivor can get.", 25, 10, "buffWRFarmhouse"),
    ("foodSmokedSalmon", "foodCharredMeat", "foodCharredMeat", "255,150,120", "Smoked Fish",
     "Slow smoked over the campfire. Light and travels well.", 5, -5, None),
]

# name, extends, icon, tint, english, desc, effect lines, unlocked_by schematic (None = known from start)
WEAPONS = [
    # utility tools
    ("toolFishingRod", "meleeWpnBladeT1HuntingKnife", "meleeWpnBladeT1HuntingKnife", "160,120,70",
     "Fishing Rod", "Strike a Chum Pile placed in water to reel in fish. Better rods catch more.",
     [pe("HarvestCount", "base_set", "1", "fishHarvest"), pe("EntityDamage", "perc_add", "-0.6")], None),
    ("toolFishingRodPro", "meleeWpnBladeT1HuntingKnife", "meleeWpnBladeT1HuntingKnife", "120,200,255",
     "Titanium Fishing Rod", "Carbon and titanium rod with a reel. Doubles your catch per strike.",
     [pe("HarvestCount", "base_set", "2", "fishHarvest"), pe("EntityDamage", "perc_add", "-0.4")], "toolFishingRodProSchematic"),
    ("toolCaptureNet", "meleeWpnClubT1BaseballBat", "meleeWpnClubT1BaseballBat", "200,200,120",
     "Capture Net", "Knock down a chicken, rabbit, boar or doe, then harvest it with this net to capture it alive for your ranch.",
     [pe("HarvestCount", "base_set", "1", "captureHarvest"), pe("EntityDamage", "perc_add", "-0.5")], None),
    ("meleeToolTitaniumPickaxe", "meleeToolPickT2SteelPickaxe", "meleeToolPickT2SteelPickaxe", "170,200,230",
     "Titanium Pickaxe", "Mines faster than steel and yields more ore.",
     [pe("BlockDamage", "perc_add", "0.35"), pe("HarvestCount", "perc_add", "0.25", "oreWoodHarvest")], "meleeToolTitaniumPickaxeSchematic"),
    # melee
    ("meleeWpnHarpoonSpear", "meleeWpnSpearT1IronSpear", "meleeWpnSpearT1IronSpear", "150,200,220",
     "Harpoon Spear", "A barbed spear that doubles as a fishing tool. Can harvest Chum Piles and causes bleeding.",
     [pe("HarvestCount", "base_set", "1", "fishHarvest"), on_hit_buff("buffWRBleed", 30)], None),
    ("meleeWpnCopperMace", "meleeWpnClubT1BaseballBat", "meleeWpnClubT1BaseballBat", "220,120,50",
     "Copper Flanged Mace", "Early-tier mace. Hits harder than a bat and can daze.",
     [pe("EntityDamage", "perc_add", "0.25"), on_hit_buff("buffWRDazed", 15)], None),
    ("meleeWpnTitaniumWarhammer", "meleeWpnSledgeT3SteelSledgehammer", "meleeWpnSledgeT3SteelSledgehammer", "170,200,230",
     "Titanium Warhammer", "Light enough to swing fast, heavy enough to fold a Juggernaut. High chance to daze.",
     [pe("EntityDamage", "perc_add", "0.3"), on_hit_buff("buffWRDazed", 35)], "meleeWpnTitaniumWarhammerSchematic"),
    ("meleeWpnFrostbiteAxe", "meleeToolAxeT2SteelAxe", "meleeToolAxeT2SteelAxe", "140,220,255",
     "Frostbite Axe", "A titanium axe with a cryo coil in the haft. Hits freeze the target, slowing it heavily.",
     [pe("EntityDamage", "perc_add", "0.4"), on_hit_buff("buffWRFrozen", 40)], "meleeWpnFrostbiteAxeSchematic"),
    ("meleeWpnTeslaGauntlet", "meleeWpnKnucklesT3SteelKnuckles", "meleeWpnKnucklesT3SteelKnuckles", "120,180,255",
     "Tesla Gauntlet", "Copper-coiled knuckles with a capacitor bank. Punches can electrocute and stun.",
     [pe("EntityDamage", "perc_add", "0.2"), on_hit_buff("buffWRShocked", 30)], "meleeWpnTeslaGauntletSchematic"),
    ("meleeWpnVampireKatana", "meleeWpnBladeT3Machete", "meleeWpnBladeT3Machete", "170,20,40",
     "Voidsteel Katana", "A blade that drinks. Hits can heal you and make the target bleed.",
     [pe("EntityDamage", "perc_add", "0.6"), on_hit_buff("buffWRLifeLeech", 50, "self"), on_hit_buff("buffWRBleed", 40)], "meleeWpnVampireKatanaSchematic"),
    # ranged
    ("gunHandgunCopperRevolver", "gunHandgunT2Magnum44", "gunHandgunT2Magnum44", "220,120,50",
     "Copper Frame Revolver", "A crude six-shooter built from salvage and copper. Cheaper than a .44, a bit weaker.",
     [pe("EntityDamage", "perc_add", "-0.15"), pe("DegradationMax", "perc_add", "-0.2")], None),
    ("gunShotgunDragonbreath", "gunShotgunT2PumpShotgun", "gunShotgunT2PumpShotgun", "255,110,30",
     "Dragonbreath Shotgun", "Tuned for magnesium shells. Targets hit are set ablaze.",
     [on_hit_buff("buffWRIgnited", 60)], "gunShotgunDragonbreathSchematic"),
    ("gunRifleTitaniumMarksman", "gunRifleT3SniperRifle", "gunRifleT3SniperRifle", "170,200,230",
     "Titanium Marksman Rifle", "Lighter, faster to reload and harder hitting than the sniper rifle.",
     [pe("EntityDamage", "perc_add", "0.35"), pe("ReloadSpeedMultiplier", "perc_add", "0.15")], "gunRifleTitaniumMarksmanSchematic"),
    ("gunBowTitaniumComposite", "gunBowT3CompoundBow", "gunBowT3CompoundBow", "170,200,230",
     "Titanium Composite Bow", "Silent death. Titanium limbs give arrows terrifying speed. Hits can pin targets in place.",
     [pe("EntityDamage", "perc_add", "0.4"), on_hit_buff("buffWRFrozen", 20)], "gunBowTitaniumCompositeSchematic"),
    ("gunMGVoidRipper", "gunMGT3M60", "gunMGT3M60", "110,40,170",
     "Void Ripper", "A voidsteel machine gun. Bullets hit harder and cause bleeding.",
     [pe("EntityDamage", "perc_add", "0.25"), pe("EntityDamage", "perc_add", "0.15"), on_hit_buff("buffWRBleed", 25)], "gunMGVoidRipperSchematic"),
    ("gunAetheriumLance", "gunRifleT3SniperRifle", "gunRifleT3SniperRifle", "60,255,200",
     "Aetherium Lance", "The pinnacle of wasteland engineering. Fires aetherium cells that burn and shock. Built from a Behemoth's heart.",
     [pe("EntityDamage", "perc_add", "1.5"), on_hit_buff("buffWRIgnited", 100), on_hit_buff("buffWRShocked", 50)], "gunAetheriumLanceSchematic"),
]

AMMO = [
    ("ammoAetheriumCell", "ammo762mmBulletAP", "ammo762mmBulletAP", "60,255,200", "Aetherium Cell",
     "Crystal-charged energy cell for the Aetherium Lance."),
    ("ammoDragonbreathShell", "ammoShotgunShell", "ammoShotgunShell", "255,110,30", "Dragonbreath Shell",
     "Magnesium-laced shotgun shell. Fits any shotgun."),
]
GUN_AMMO = {"gunAetheriumLance": "ammoAetheriumCell"}

# name, extends, icon, tint, english, desc, buff given, buffs cured
MEDS = [
    ("medicalPlagueAntitoxin", "drugAntibiotics", "drugAntibiotics", "120,255,60", "Plague Antitoxin",
     "Cures Plague Sickness and grants 5 minutes of immunity.", "buffWRPlagueImmune", ["buffWRPlague"]),
    ("medicalWarmingTonic", "drugAntibiotics", "drinkJarCoffee", "255,140,60", "Warming Tonic",
     "Fish oil, coffee and flowers. Thaws Frostbite and keeps the cold out.", "buffWRWarm", ["buffWRFrozen"]),
    ("medicalAetheriumSerum", "drugAntibiotics", "drugAntibiotics", "60,255,200", "Aetherium Serum",
     "End-game serum. Massive regeneration and damage resistance for 3 minutes. Cures plague, frostbite and bleeding.",
     "buffWRAetherium", ["buffWRPlague", "buffWRFrozen", "buffWRBleed"]),
]

SCHEMATICS = [w[7] for w in WEAPONS if w[7]] + ["ammoAetheriumCellSchematic", "medicalAetheriumSerumSchematic",
                                                "resourceVoidsteelSchematic", "resourceAetheriumCoreSchematic"]
SCHEMATIC_UNLOCKS = {s: s[:-len("Schematic")] for s in SCHEMATICS}

# result, count, area (None = backpack), time, tool, ingredients
RECIPES = [
    # refining
    ("resourceCopperWire", 2, "workbench", 15, None, [("resourceWRCopperOre", 10), ("resourceScrapPolymers", 1)]),
    ("resourceElectricParts", 1, "workbench", 20, None, [("resourceCopperWire", 3), ("resourceScrapPolymers", 2)]),
    ("resourceWRTitaniumIngot", 1, "chemistryStation", 40, None, [("resourceWRTitaniumOre", 12), ("resourceCoal", 4), ("resourceAcid", 1)]),
    ("resourceVoidsteel", 1, "chemistryStation", 90, None, [("resourceWRTitaniumIngot", 3), ("resourceVoidShard", 6), ("resourceMutagenSample", 1)]),
    ("resourceAetheriumCore", 1, "workbench", 240, None, [("resourceAetheriumCrystal", 3), ("resourceVoidsteel", 4), ("resourceElectricParts", 10)]),
    ("resourceFishOil", 2, "campfire", 30, "toolCookingPot", [("foodRawFish", 3)]),
    ("resourceFishBait", 4, None, 5, None, [("foodRottingFlesh", 1), ("foodCropCorn", 1)]),
    ("resourceFeedPellets", 4, None, 10, None, [("foodCropCorn", 2), ("resourceFishBones", 2), ("resourceYuccaFibers", 2)]),
    # tools
    ("toolFishingRod", 1, None, 30, None, [("resourceWood", 8), ("resourceFeather", 2), ("resourceScrapIron", 3), ("resourcePlantFibers", 10)]),
    ("toolFishingRodPro", 1, "workbench", 90, None, [("resourceWRTitaniumIngot", 4), ("resourceSpring", 2), ("resourceScrapPolymers", 6), ("resourceCopperWire", 4)]),
    ("toolCaptureNet", 1, None, 30, None, [("resourceWood", 6), ("resourcePlantFibers", 30), ("resourceRockSmall", 4)]),
    ("meleeToolTitaniumPickaxe", 1, "workbench", 120, None, [("resourceWRTitaniumIngot", 10), ("resourceWood", 10), ("resourceLeather", 4), ("resourceDuctTape", 2)]),
    # weapons
    ("meleeWpnHarpoonSpear", 1, "workbench", 60, None, [("resourceForgedIron", 6), ("resourceWood", 8), ("resourceLeather", 2)]),
    ("meleeWpnCopperMace", 1, "workbench", 45, None, [("resourceCopperWire", 6), ("resourceWood", 8), ("resourceLeather", 2)]),
    ("meleeWpnTitaniumWarhammer", 1, "workbench", 150, None, [("resourceWRTitaniumIngot", 12), ("resourceForgedSteel", 6), ("resourceLeather", 6), ("resourceDuctTape", 4)]),
    ("meleeWpnFrostbiteAxe", 1, "workbench", 150, None, [("resourceWRTitaniumIngot", 10), ("resourceElectricParts", 6), ("resourceCopperWire", 6), ("resourceDuctTape", 4)]),
    ("meleeWpnTeslaGauntlet", 1, "workbench", 150, None, [("resourceWRTitaniumIngot", 6), ("resourceCopperWire", 12), ("resourceElectricParts", 8), ("resourceLeather", 4)]),
    ("meleeWpnVampireKatana", 1, "workbench", 300, None, [("resourceVoidsteel", 8), ("resourceMutagenSample", 6), ("resourceLeather", 6)]),
    ("gunHandgunCopperRevolver", 1, "workbench", 60, None, [("resourceCopperWire", 8), ("resourceMechanicalParts", 4), ("resourceSpring", 2), ("resourceWood", 4)]),
    ("gunShotgunDragonbreath", 1, "workbench", 180, None, [("resourceForgedSteel", 12), ("resourceMechanicalParts", 10), ("resourceSpring", 4), ("resourceWRTitaniumIngot", 4)]),
    ("gunRifleTitaniumMarksman", 1, "workbench", 240, None, [("resourceWRTitaniumIngot", 14), ("resourceMechanicalParts", 14), ("resourceSpring", 6), ("resourceScrapPolymers", 10)]),
    ("gunBowTitaniumComposite", 1, "workbench", 180, None, [("resourceWRTitaniumIngot", 8), ("resourceSpring", 6), ("resourceScrapPolymers", 8), ("resourceLeather", 4)]),
    ("gunMGVoidRipper", 1, "workbench", 360, None, [("resourceVoidsteel", 10), ("resourceMechanicalParts", 20), ("resourceSpring", 8), ("resourceWRTitaniumIngot", 8)]),
    ("gunAetheriumLance", 1, "workbench", 600, None, [("resourceAetheriumCore", 2), ("resourceVoidsteel", 12), ("resourceElectricParts", 20), ("resourceWRTitaniumIngot", 10)]),
    ("ammoDragonbreathShell", 6, "workbench", 30, None, [("ammoShotgunShell", 6), ("resourceGunPowder", 4), ("resourceFishOil", 1)]),
    ("ammoAetheriumCell", 5, "workbench", 60, None, [("resourceAetheriumCrystal", 1), ("resourceCopperWire", 2), ("resourceScrapPolymers", 2)]),
    # medicine
    ("medicalPlagueAntitoxin", 1, "chemistryStation", 60, None, [("resourceMutagenSample", 1), ("drugAntibiotics", 1), ("foodHoney", 1)]),
    ("medicalWarmingTonic", 1, "campfire", 30, "toolCookingPot", [("resourceFishOil", 1), ("drinkJarCoffee", 1), ("foodCropChrysanthemum", 1)]),
    ("medicalAetheriumSerum", 1, "chemistryStation", 180, None, [("resourceAetheriumCrystal", 1), ("resourceMutagenSample", 3), ("medicalFirstAidKit", 1)]),
    # food
    ("foodGrilledFish", 1, "campfire", 25, "toolCookingGrill", [("foodRawFish", 1)]),
    ("foodSmokedSalmon", 1, "campfire", 60, None, [("foodRawFish", 2), ("resourceWood", 4)]),
    ("foodFishStew", 1, "campfire", 60, "toolCookingPot", [("foodRawFish", 2), ("foodCropPotato", 2), ("foodCropCorn", 1), ("drinkJarBoiledWater", 1)]),
    ("foodSushiPlatter", 1, "campfire", 45, "toolCookingPot", [("foodRawFish", 2), ("foodCropCorn", 3), ("drinkJarBoiledWater", 1)]),
    ("foodFishAndChips", 1, "campfire", 45, "toolCookingPot", [("foodRawFish", 2), ("foodCropPotato", 2), ("resourceAnimalFat", 2)]),
    ("foodKoiFeast", 1, "campfire", 120, "toolCookingPot", [("foodGoldenKoi", 1), ("foodCropPotato", 3), ("foodHoney", 1), ("drinkJarBoiledWater", 2)]),
    ("foodCheeseWheel", 1, "campfire", 180, "toolCookingPot", [("foodMilkJar", 4), ("resourceCrushedSand", 1)]),
    ("foodCustard", 1, "campfire", 45, "toolCookingPot", [("foodEgg", 2), ("foodMilkJar", 1), ("foodHoney", 1)]),
    ("foodFarmBreakfast", 1, "campfire", 60, "toolCookingGrill", [("foodEgg", 2), ("foodRawMeat", 2), ("foodCheeseWheel", 1), ("foodMilkJar", 1)]),
    # fishing / ranch blocks
    ("fishChumPile", 1, None, 10, None, [("resourceFishBait", 3), ("resourceRockSmall", 6)]),
    ("fishTrapEmpty", 1, "workbench", 60, None, [("resourceWood", 20), ("resourcePlantFibers", 40), ("resourceScrapIron", 10)]),
    ("farmBeeBoxEmpty", 1, "workbench", 90, None, [("resourceWood", 30), ("resourceWRQueenBee", 1), ("resourceCloth", 6)]),
]

# key, english, captured from (vanilla entity) or None, products
FARMS = [
    ("Coop", "Chicken Coop", "animalChicken", [("foodEgg", "2,4"), ("resourceFeather", "2,5")]),
    ("Hutch", "Rabbit Hutch", "animalRabbit", [("foodRawMeat", "2,3"), ("resourceLeather", "1,2")]),
    ("PigPen", "Boar Pen", "animalBoar", [("foodRawMeat", "4,7"), ("resourceAnimalFat", "2,4")]),
    ("Dairy", "Dairy Doe Pen", "animalDoe", [("foodMilkJar", "2,3"), ("resourceLeather", "1,1")]),
    ("BeeBox", "Bee Box", None, [("foodHoney", "2,4")]),
    ("FishTrap", "Fish Trap", None, [("foodRawFish", "2,4"), ("resourceFishBones", "1,3")]),
]
FARM_FEED = {"Coop": "resourceFeedPellets", "Hutch": "resourceFeedPellets", "PigPen": "resourceFeedPellets",
             "Dairy": "resourceFeedPellets", "BeeBox": "foodCropChrysanthemum", "FishTrap": "resourceFishBait"}
FARM_MINUTES = {"Coop": 45, "Hutch": 60, "PigPen": 90, "Dairy": 75, "BeeBox": 120, "FishTrap": 40}


def farm_names(key):
    if key == "BeeBox":
        hungry = "farmBeeBoxEmpty"
    elif key == "FishTrap":
        hungry = "fishTrapEmpty"
    else:
        hungry = f"farm{key}Hungry"
    return hungry, f"farm{key}Growing", f"farm{key}Ready"


# name, extends, english, hp+%, dmg+%, speed+%, xp, extra effect lines, loot list, spawn groups
ZOMBIES = [
    ("zombieAshWalker", "zombieMoeRadiated", "Ash Walker", 1.0, 0.2, 0.0, 900,
     [on_hit_buff("buffWRIgnited", 50)], "wrLootAsh", ["ZombiesBurntForest", "ZombiesWasteland", "ZombiesNight"]),
    ("zombieFrostRevenant", "zombieSoldierRadiated", "Frost Revenant", 1.2, 0.1, 0.0, 1000,
     [on_hit_buff("buffWRFrozen", 60)], "wrLootFrost", ["SnowZombies", "ZombiesNight"]),
    ("zombiePlagueBloater", "zombieFatCopRadiated", "Plague Bloater", 1.5, 0.0, -0.1, 1100,
     [on_hit_buff("buffWRPlague", 75)], "wrLootPlague", ["ZombiesAll", "ZombiesWasteland"]),
    ("zombieIronclad", "zombieSoldierFeral", "Ironclad Juggernaut", 3.0, 0.3, -0.2, 1600,
     [pe("PhysicalDamageResist", "base_add", "35"), on_hit_buff("buffWRDazed", 40)], "wrLootIronclad", ["ZombiesWasteland", "ZombiesWastelandNight"]),
    ("zombieHuskSprinter", "zombieNurseFeral", "Husk Sprinter", -0.3, 0.0, 0.45, 600,
     [on_hit_buff("buffWRBleed", 35)], "wrLootCommon", ["ZombiesAll", "ZombiesNight"]),
    ("zombieVoidWight", "zombieWightRadiated", "Void Wight", 1.0, 0.35, 0.1, 2200,
     [on_hit_buff("buffWRVoidDrain", 50)], "wrLootVoid", ["ZombiesWastelandNight", "ZombiesBurntForest"]),
    ("zombieBroodSpider", "zombieSpiderRadiated", "Brood Crawler", 0.6, 0.15, 0.15, 1000,
     [on_hit_buff("buffWRPlague", 40)], "wrLootPlague", ["ZombiesAll", "ZombiesNight"]),
    ("zombieDeepMiner", "zombieUtilityWorker", "Deep Miner", 0.8, 0.25, 0.0, 800,
     [on_hit_buff("buffWRDazed", 25)], "wrLootMiner", ["ZombiesAll", "SnowZombies", "ZombiesWasteland"]),
    ("zombieBehemoth", "zombieFatHawaiianRadiated", "The Behemoth", 14.0, 1.5, -0.15, 15000,
     [pe("PhysicalDamageResist", "base_add", "50"), on_hit_buff("buffWRDazed", 80), on_hit_buff("buffWRPlague", 50)],
     "wrLootBoss", ["ZombiesWastelandNight"]),
]
ZOMBIE_SPAWN_WEIGHT = {"zombieBehemoth": 0.02, "zombieIronclad": 0.15, "zombieVoidWight": 0.12}
ZOMBIE_DESCS = {
    "zombieAshWalker": "A smouldering corpse that sets survivors on fire.",
    "zombieFrostRevenant": "A frozen soldier. Its touch freezes the blood and slows you to a crawl.",
    "zombiePlagueBloater": "A swollen cop full of plague. Hits cause Plague Sickness.",
    "zombieIronclad": "Wrapped in scrap armour. Shrugs off bullets and dazes with every blow.",
    "zombieHuskSprinter": "Fragile but terrifyingly fast. Lacerates on contact.",
    "zombieVoidWight": "A wight corrupted by void energy. Drains stamina and drops void shards.",
    "zombieBroodSpider": "A radiated crawler carrying plague.",
    "zombieDeepMiner": "A miner that never left the tunnels. Often carries ore.",
    "zombieBehemoth": "Boss. A mountain of radiated flesh roaming the wasteland at night. Drops Aetherium and end-game schematics.",
}

# loot list -> [(item, count, prob)]
LOOT = {
    "wrLootCommon": [("resourceMutagenSample", "1", 0.15), ("resourceCopperWire", "1,3", 0.3), ("resourceFishBait", "1,2", 0.2)],
    "wrLootAsh": [("resourceCoal", "3,8", 0.6), ("resourceMutagenSample", "1", 0.3), ("gunShotgunDragonbreathSchematic", "1", 0.04)],
    "wrLootFrost": [("resourceWRTitaniumOre", "4,10", 0.5), ("resourceMutagenSample", "1", 0.3), ("meleeWpnFrostbiteAxeSchematic", "1", 0.04),
                    ("medicalWarmingTonic", "1", 0.1)],
    "wrLootPlague": [("resourceMutagenSample", "1,2", 0.6), ("medicalPlagueAntitoxin", "1", 0.08)],
    "wrLootIronclad": [("resourceWRTitaniumIngot", "1,3", 0.5), ("resourceForgedSteel", "3,8", 0.6), ("meleeWpnTitaniumWarhammerSchematic", "1", 0.06),
                       ("meleeToolTitaniumPickaxeSchematic", "1", 0.06), ("gunRifleTitaniumMarksmanSchematic", "1", 0.04)],
    "wrLootVoid": [("resourceVoidShard", "2,5", 0.9), ("resourceMutagenSample", "1,2", 0.5), ("resourceVoidsteelSchematic", "1", 0.06),
                   ("meleeWpnVampireKatanaSchematic", "1", 0.03), ("gunMGVoidRipperSchematic", "1", 0.03)],
    "wrLootMiner": [("resourceWRCopperOre", "8,20", 0.6), ("resourceWRTitaniumOre", "4,12", 0.3), ("resourceVoidShard", "1,2", 0.05),
                    ("meleeToolTitaniumPickaxeSchematic", "1", 0.03), ("meleeWpnTeslaGauntletSchematic", "1", 0.03)],
    "wrLootBoss": [("resourceAetheriumCrystal", "2,4", 1.0), ("resourceVoidsteel", "2,5", 1.0), ("gunAetheriumLanceSchematic", "1", 0.35),
                   ("ammoAetheriumCellSchematic", "1", 0.5), ("medicalAetheriumSerumSchematic", "1", 0.5), ("resourceAetheriumCoreSchematic", "1", 0.5),
                   ("gunBowTitaniumCompositeSchematic", "1", 0.3), ("toolFishingRodProSchematic", "1", 0.3)],
}

# name, english, desc, icon, color, duration (s), effects
BUFFS = [
    ("buffWRIgnited", "Burning", "You are on fire!", "ui_game_symbol_fire", "255,100,0", 6, [pe("HealthChangeOT", "base_add", "-6")]),
    ("buffWRFrozen", "Frostbite", "Your limbs are freezing. Movement is heavily slowed.", "ui_game_symbol_cold", "120,200,255", 8,
     [pe("WalkSpeed", "perc_add", "-0.4"), pe("RunSpeed", "perc_add", "-0.45"), pe("JumpStrength", "perc_add", "-0.5")]),
    ("buffWRShocked", "Electrocuted", "Current locks the muscles.", "ui_game_symbol_electric_power", "120,180,255", 3,
     [pe("WalkSpeed", "perc_add", "-0.9"), pe("RunSpeed", "perc_add", "-0.9"), pe("HealthChangeOT", "base_add", "-4")]),
    ("buffWRDazed", "Dazed", "Your head is ringing. Movement slowed.", "ui_game_symbol_stun", "255,255,120", 4,
     [pe("WalkSpeed", "perc_add", "-0.5"), pe("RunSpeed", "perc_add", "-0.5")]),
    ("buffWRBleed", "Lacerated", "Deep wounds. You lose health every second.", "ui_game_symbol_bleeding", "200,0,0", 10,
     [pe("HealthChangeOT", "base_add", "-2")]),
    ("buffWRPlague", "Plague Sickness", "Drains stamina and health. Cure it with Plague Antitoxin.", "ui_game_symbol_sickness", "120,255,60", 300,
     [pe("HealthChangeOT", "base_add", "-0.25"), pe("StaminaChangeOT", "perc_add", "-0.5"), pe("StaminaMax", "perc_add", "-0.2")]),
    ("buffWRVoidDrain", "Void Drain", "The void pulls at your strength.", "ui_game_symbol_agility", "110,40,170", 10,
     [pe("StaminaChangeOT", "base_add", "-5"), pe("EntityDamage", "perc_add", "-0.25")]),
    ("buffWRLifeLeech", "Blood Leech", "Stolen life flows into you.", "ui_game_symbol_heal", "170,20,40", 3, [pe("HealthChangeOT", "base_add", "4")]),
    ("buffWRFishOil", "Omega Boost", "Improved stamina regeneration.", "ui_game_symbol_stamina", "230,200,80", 600, [pe("StaminaChangeOT", "perc_add", "0.15")]),
    ("buffWRFocused", "Focused", "Faster reload.", "ui_game_symbol_perception", "240,180,170", 600,
     [pe("ReloadSpeedMultiplier", "perc_add", "0.15")]),
    ("buffWRWellFed", "Well Fed", "More maximum stamina.", "ui_game_symbol_hunger", "230,200,120", 900, [pe("StaminaMax", "base_add", "15")]),
    ("buffWRComfort", "Comfort Food", "Slowly regenerating health.", "ui_game_symbol_heal", "250,230,140", 120, [pe("HealthChangeOT", "base_add", "0.3")]),
    ("buffWRFarmhouse", "Farmhouse Strength", "Well fed, comforted and ready for anything.", "ui_game_symbol_hunger", "255,200,150", 1200,
     [pe("StaminaMax", "base_add", "20"), pe("HealthChangeOT", "base_add", "0.2"), pe("CarryCapacity", "base_add", "3")]),
    ("buffWRLegendaryFeast", "Legendary Feast", "Health regeneration and infection resistance.", "ui_game_symbol_heal", "255,210,60", 3600,
     [pe("HealthChangeOT", "base_add", "0.5"), pe("BuffResistance", "base_add", "0.5", "buffInjuryInfection01,buffInjuryInfection02")]),
    ("buffWRPlagueImmune", "Plague Immunity", "Immune to Plague Sickness.", "ui_game_symbol_medical", "120,255,60", 300,
     [pe("BuffResistance", "base_add", "1", "buffWRPlague")]),
    ("buffWRWarm", "Warmed", "Immune to Frostbite and protected from the cold.", "ui_game_symbol_hot", "255,140,60", 600,
     [pe("BuffResistance", "base_add", "1", "buffWRFrozen"), pe("HypothermalResist", "base_add", "20")]),
    ("buffWRAetherium", "Aetherium Surge", "Massive regeneration and damage resistance.", "ui_game_symbol_medical", "60,255,200", 180,
     [pe("HealthChangeOT", "base_add", "3"), pe("PhysicalDamageResist", "base_add", "25"), pe("StaminaChangeOT", "perc_add", "0.5")]),
]


# ===========================================================================
# GEOLOGY EXPANSION: 15 more ores, 15 refined materials, solar & power chain
# Only vanilla parents that already loaded cleanly on V3 are used for blocks
# (terrOreIron/Lead/Coal/PotassiumNitrate) and items (resourceRockSmall,
# resourceForgedSteel, resourceElectricParts). Run tools/Check-V3.ps1 on the
# player's PC before launching to verify every vanilla name against V3.
# ===========================================================================
_GEO = [
    # key, english ore name, base block, icon tint, biomes, prob, ore desc, refined key, refined english, refined desc, refined base
    ("Tin", "Cassiterite (Tin Ore)", "terrOreLead", "190,190,170", ["pine_forest", "burnt_forest"], 0.004,
     "Heavy brown crystals of tin oxide.", "Tin Ingot", "Soft white metal. Alloy it with copper to make bronze."),
    ("Zinc", "Sphalerite (Zinc Ore)", "terrOreLead", "150,140,90", ["burnt_forest", "desert"], 0.004,
     "Resinous zinc sulfide ore.", "Zinc Ingot", "Alloy it with copper to make brass, the metal of cartridges."),
    ("Nickel", "Pentlandite (Nickel Ore)", "terrOreIron", "170,160,110", ["snow", "pine_forest"], 0.003,
     "Bronze-yellow nickel ore.", "Nickel Ingot", "Corrosion resistant. Needed for stainless steel and batteries."),
    ("Silver", "Argentite (Silver Ore)", "terrOreIron", "200,200,210", ["desert", "snow"], 0.0022,
     "Dark ore that streaks silver when scratched.", "Silver Bar", "The best electrical conductor. Needed for solar cells."),
    ("Gold", "Gold Vein", "terrOreIron", "255,200,40", ["desert", "wasteland"], 0.0012,
     "Quartz threaded with real gold.", "Gold Bar", "Traders value it above anything. Mint it into Dukes at a workbench."),
    ("Quartz", "Quartz Crystal", "terrOrePotassiumNitrate", "240,240,255", ["desert", "snow"], 0.004,
     "Clear silica crystals.", "Silicon Wafer", "Purified silicon, sliced thin. The heart of every solar cell."),
    ("Lithium", "Spodumene (Lithium Ore)", "terrOrePotassiumNitrate", "220,180,220", ["snow"], 0.0025,
     "Pale pink lithium-bearing crystals.", "Lithium Cell", "A rechargeable lithium cell. Build batteries from these."),
    ("Cobalt", "Cobaltite (Cobalt Ore)", "terrOreIron", "80,110,220", ["wasteland", "burnt_forest"], 0.0018,
     "Silver-pink ore with a blue bloom.", "Cobalt Ingot", "Hard, heat-resistant metal for high-tier alloys and batteries."),
    ("Tungsten", "Wolframite (Tungsten Ore)", "terrOreCoal", "70,70,80", ["snow", "wasteland"], 0.0016,
     "Very heavy black ore.", "Tungsten Carbide", "Nearly as hard as diamond. Makes the best drill bits and armour plates."),
    ("Chromium", "Chromite (Chromium Ore)", "terrOreCoal", "90,100,90", ["burnt_forest", "pine_forest"], 0.0025,
     "Black metallic chromium ore.", "Chromium Ingot", "Add to steel and nickel for stainless steel."),
    ("Platinum", "Native Platinum", "terrOreIron", "220,225,235", ["wasteland"], 0.0007,
     "Rare grains of native platinum.", "Platinum Catalyst", "A catalytic mesh that doubles chemistry output. Needed for fuel rods and serums."),
    ("Uranium", "Pitchblende (Uranium Ore)", "terrOreCoal", "120,255,80", ["wasteland"], 0.0006,
     "Radioactive. Holding it in your hand slowly burns you.", "Uranium Fuel Rod", "Enriched fuel rod. Radioactive while held. Powers the Atomic Battery."),
    ("Sulfur", "Sulfur Deposit", "terrOrePotassiumNitrate", "240,220,60", ["burnt_forest", "desert"], 0.004,
     "Yellow brimstone crystals that smell of rotten eggs.", "Sulfur Powder", "Ground sulfur. A second recipe for gunpowder."),
    ("RareEarth", "Monazite (Rare Earth Ore)", "terrOreLead", "180,120,90", ["pine_forest", "desert"], 0.0018,
     "Reddish ore rich in neodymium.", "Neodymium Magnet", "An extremely strong magnet. Needed for motors, generators and electronics."),
    ("Meteorite", "Meteoric Iron", "terrOreIron", "120,90,140", ["wasteland", "snow"], 0.0004,
     "Iron that fell from the sky. Very rare.", "Meteoric Steel", "Steel forged from meteoric iron. Legendary blades are made from it."),
]

ITEM_EFFECTS = {}
for (k, ore_en, base, tint, biomes, prob, ore_desc, ref_en, ref_desc) in _GEO:
    ore_item, ref_item, block = f"resource{k}Ore", f"resource{k}Refined", f"terrOre{k}"
    RESOURCES.append((ore_item, "resourceRockSmall", "resourceRockSmall", tint, 6000, 6, ore_en, ore_desc))
    RESOURCES.append((ref_item, "resourceForgedSteel", "resourceForgedSteel", tint, 500, 40, ref_en, ref_desc))
    ORES.append((block, base, ore_item, biomes, prob, ore_en))

# Uranium burns while held
ITEM_EFFECTS["resourceUraniumOre"] = [pe("HealthChangeOT", "base_add", "-0.5")]
ITEM_EFFECTS["resourceUraniumRefined"] = [pe("HealthChangeOT", "base_add", "-1")]

# Craftable components from the new metals
RESOURCES += [
    ("resourceWRBronzeIngot", "resourceForgedSteel", "resourceForgedSteel", "205,127,50", 500, 30,
     "Bronze Ingot", "Copper and tin. Tougher than iron and doesn't rust."),
    ("resourceBrassIngot", "resourceForgedSteel", "resourceForgedSteel", "225,190,80", 500, 30,
     "Brass Ingot", "Copper and zinc. Used for casings and precision parts."),
    ("resourceStainlessSteel", "resourceForgedSteel", "resourceForgedSteel", "210,215,220", 500, 80,
     "Stainless Steel", "Steel, chromium and nickel. Takes much longer to wear down."),
    ("resourceSolarPanelKit", "resourceElectricParts", "resourceElectricParts", "60,90,200", 50, 300,
     "Solar Panel Kit", "Silicon wafers in a silver grid, sealed under glass. Assemble solar cells from it."),
    ("resourceAtomicBattery", "resourceElectricParts", "resourceElectricParts", "120,255,80", 10, 4000,
     "Atomic Battery", "A sealed uranium decay cell. Unlocks the strongest power gear and end-game weapons."),
]

RECIPES += [
    # refining (chemistry station for exotic metals, workbench for simple ones)
    ("resourceTinRefined", 1, "workbench", 20, None, [("resourceTinOre", 10), ("resourceCoal", 2)]),
    ("resourceZincRefined", 1, "workbench", 20, None, [("resourceZincOre", 10), ("resourceCoal", 2)]),
    ("resourceNickelRefined", 1, "chemistryStation", 40, None, [("resourceNickelOre", 10), ("resourceCoal", 3)]),
    ("resourceSilverRefined", 1, "chemistryStation", 40, None, [("resourceSilverOre", 10), ("resourceAcid", 1)]),
    ("resourceGoldRefined", 1, "chemistryStation", 60, None, [("resourceGoldOre", 12), ("resourceAcid", 1)]),
    ("resourceQuartzRefined", 2, "chemistryStation", 40, None, [("resourceQuartzOre", 8), ("resourceCoal", 2)]),
    ("resourceLithiumRefined", 1, "chemistryStation", 50, None, [("resourceLithiumOre", 8), ("resourceAcid", 1), ("resourceScrapPolymers", 2)]),
    ("resourceCobaltRefined", 1, "chemistryStation", 50, None, [("resourceCobaltOre", 10), ("resourceCoal", 3)]),
    ("resourceTungstenRefined", 1, "chemistryStation", 80, None, [("resourceTungstenOre", 12), ("resourceCoal", 6)]),
    ("resourceChromiumRefined", 1, "chemistryStation", 40, None, [("resourceChromiumOre", 10), ("resourceCoal", 3)]),
    ("resourcePlatinumRefined", 1, "chemistryStation", 120, None, [("resourcePlatinumOre", 10), ("resourceAcid", 2)]),
    ("resourceUraniumRefined", 1, "chemistryStation", 180, None, [("resourceUraniumOre", 10), ("resourceAcid", 3), ("resourcePlatinumRefined", 1)]),
    ("resourceSulfurRefined", 4, "workbench", 10, None, [("resourceSulfurOre", 4)]),
    ("resourceRareEarthRefined", 1, "chemistryStation", 60, None, [("resourceRareEarthOre", 10), ("resourceAcid", 1)]),
    ("resourceMeteoriteRefined", 1, "workbench", 120, None, [("resourceMeteoriteOre", 6), ("resourceForgedSteel", 2), ("resourceCoal", 4)]),
    # alloys
    ("resourceWRBronzeIngot", 2, "workbench", 20, None, [("resourceCopperWire", 3), ("resourceTinRefined", 1)]),
    ("resourceBrassIngot", 2, "workbench", 20, None, [("resourceCopperWire", 3), ("resourceZincRefined", 1)]),
    ("resourceStainlessSteel", 2, "workbench", 40, None, [("resourceForgedSteel", 2), ("resourceChromiumRefined", 1), ("resourceNickelRefined", 1)]),
    # uses of the new metals in vanilla systems
    ("resourceGunPowder", 6, "chemistryStation", 10, None, [("resourceSulfurRefined", 2), ("resourceCoal", 2)]),
    ("resourceElectricParts", 3, "workbench", 25, None, [("resourceRareEarthRefined", 1), ("resourceCopperWire", 2), ("resourceScrapPolymers", 2)]),
    ("resourceMechanicalParts", 4, "workbench", 25, None, [("resourceBrassIngot", 1), ("resourceSpring", 1)]),
    ("casinoCoin", 250, "workbench", 30, None, [("resourceGoldRefined", 1)]),
    # SOLAR & POWER: make trader-only solar gear craftable
    ("resourceSolarPanelKit", 1, "workbench", 120, None, [("resourceQuartzRefined", 4), ("resourceSilverRefined", 1), ("resourceCopperWire", 4), ("resourceScrapPolymers", 4)]),
    ("solarCell", 1, "workbench", 180, None, [("resourceSolarPanelKit", 1), ("resourceElectricParts", 4)]),
    ("solarbank", 1, "workbench", 300, None, [("resourceStainlessSteel", 10), ("resourceElectricParts", 15), ("resourceRareEarthRefined", 4), ("resourceLithiumRefined", 4)]),
    ("carBattery", 1, "workbench", 90, None, [("resourceLithiumRefined", 4), ("resourceCobaltRefined", 1), ("resourceScrapPolymers", 4)]),
    ("resourceAtomicBattery", 1, "workbench", 600, None, [("resourceUraniumRefined", 2), ("resourceTungstenRefined", 2), ("resourceLithiumRefined", 4), ("resourceElectricParts", 10)]),
]

# Tools & weapons from the new metals
WEAPONS += [
    ("meleeToolBronzePickaxe", "meleeToolPickT2SteelPickaxe", "meleeToolPickT2SteelPickaxe", "205,127,50",
     "Bronze Pickaxe", "An early pickaxe that mines a little better than iron.",
     [pe("BlockDamage", "perc_add", "-0.15")], None),
    ("meleeToolTungstenPickaxe", "meleeToolPickT2SteelPickaxe", "meleeToolPickT2SteelPickaxe", "70,70,80",
     "Tungsten Carbide Pickaxe", "Chews through stone and ore at twice the speed of steel.",
     [pe("BlockDamage", "perc_add", "1.0"), pe("HarvestCount", "perc_add", "0.4", "oreWoodHarvest")], None),
    ("gunHandgunGoldenRevolver", "gunHandgunT2Magnum44", "gunHandgunT2Magnum44", "255,200,40",
     "Golden Desert Eagle", "Gold-plated stainless revolver. Heavier hits, and traders pay a fortune for it.",
     [pe("EntityDamage", "perc_add", "0.3")], None),
    ("meleeWpnMeteoricBlade", "meleeWpnBladeT3Machete", "meleeWpnBladeT3Machete", "120,90,140",
     "Meteoric Blade", "A blade forged from fallen star-iron. Huge damage and frequent bleeding.",
     [pe("EntityDamage", "perc_add", "0.9"), on_hit_buff("buffWRBleed", 50)], None),
    ("meleeWpnAtomicHammer", "meleeWpnSledgeT3SteelSledgehammer", "meleeWpnSledgeT3SteelSledgehammer", "120,255,80",
     "Atomic Warhammer", "A tungsten hammer with an atomic battery in the head. Hits burn, shock and daze.",
     [pe("EntityDamage", "perc_add", "1.0"), on_hit_buff("buffWRIgnited", 50), on_hit_buff("buffWRShocked", 40), on_hit_buff("buffWRDazed", 50)], None),
]
RECIPES += [
    ("meleeToolBronzePickaxe", 1, "workbench", 60, None, [("resourceWRBronzeIngot", 6), ("resourceWood", 6), ("resourceLeather", 2)]),
    ("meleeToolTungstenPickaxe", 1, "workbench", 180, None, [("resourceTungstenRefined", 6), ("resourceStainlessSteel", 4), ("resourceLeather", 4)]),
    ("gunHandgunGoldenRevolver", 1, "workbench", 120, None, [("resourceGoldRefined", 4), ("resourceStainlessSteel", 4), ("resourceMechanicalParts", 6), ("resourceSpring", 2)]),
    ("meleeWpnMeteoricBlade", 1, "workbench", 240, None, [("resourceMeteoriteRefined", 6), ("resourceLeather", 4)]),
    ("meleeWpnAtomicHammer", 1, "workbench", 600, None, [("resourceAtomicBattery", 1), ("resourceTungstenRefined", 8), ("resourceStainlessSteel", 6)]),
]

# ===========================================================================
# EXPANSION 2: armour sets, new crops, cooking chains
# ===========================================================================
# --- Armour: 3 sets x 4 pieces, extending vanilla V1/V3 armour (verified by Check-V3.ps1)
_ARMOR_SETS = [
    # key, english, vanilla set to extend, tint, per-piece effects, recipe metal, desc
    ("Lead", "Lead-Lined", "Miner", "120,120,130",
     [pe("HealthChangeOT", "base_add", "0.15"), pe("BuffResistance", "base_add", "0.25", "buffWRPlague")],
     "resourceForgedIron", "Lead sheets sewn into thick canvas. Each piece cancels some uranium radiation and resists plague."),
    ("Tungsten", "Tungsten Plate", "Raider", "70,70,80",
     [pe("PhysicalDamageResist", "base_add", "8"), pe("WalkSpeed", "perc_add", "-0.04"), pe("RunSpeed", "perc_add", "-0.04")],
     "resourceTungstenRefined", "Tungsten carbide plates. Each piece blocks a lot of damage, but you move slower."),
    ("Meteoric", "Meteoric", "Assassin", "120,90,140",
     [pe("EntityDamage", "perc_add", "0.06"), on_hit_buff("buffWRLifeLeech", 8, "self")],
     "resourceMeteoriteRefined", "Star-iron mail. Each piece adds damage and a chance to heal when you hit."),
]
_PIECES = [("Helmet", "Helmet", 4), ("Outfit", "Chest Armor", 8), ("Gloves", "Gloves", 3), ("Boots", "Boots", 3)]
for (key, en, vset, tint, effects, metal, desc) in _ARMOR_SETS:
    for (piece, pen, cost) in _PIECES:
        n, base = f"armor{key}{piece}", f"armor{vset}{piece}"
        WEAPONS.append((n, base, base, tint, f"{en} {pen}", desc, effects, None))
        RECIPES.append((n, 1, "workbench", 60 + cost * 10, None,
                        [(metal, cost * 2), ("resourceLeather", cost), ("resourceCloth", cost * 2), ("resourceDuctTape", 2)]))

# --- New crops (grow like corn: needs farm plot, sunlight, water) ---------------
# key, english crop, english seed, tint, minutes per stage, harvest count
CROPS = [
    ("Wheat", "Wheat", "Wheat Seeds", "230,200,110", 60, "3,4"),
    ("Rice", "Rice", "Rice Seedlings", "240,240,220", 70, "3,4"),
    ("Cotton", "Cotton", "Cotton Seeds", "250,250,250", 70, "3,5"),
    ("CoffeeBean", "Coffee Beans", "Coffee Plant", "110,70,40", 90, "2,4"),
    ("Chili", "Chili Pepper", "Chili Seeds", "220,40,30", 60, "2,4"),
]
CROP_BLOCKS = []
for (k, en, seed_en, tint, minutes, count) in CROPS:
    crop = f"foodCrop{k}"
    RESOURCES.append((crop, "foodCropCorn", "foodCropCorn", tint, 100, 5, en, f"Fresh {en.lower()}. Plant the seeds in a farm plot."))
    CROP_BLOCKS.append((k, en, seed_en, crop, minutes, count))
    RECIPES.append((f"planted{k}1", 1, None, 10, None, [(crop, 5)]))

# --- Cooking & crafting chains from the crops --------------------------------
RESOURCES += [
    ("resourceFlour", "resourceRockSmall", "resourceCrushedSand", "245,240,225", 500, 3, "Flour", "Ground wheat. Bake it into bread."),
]
FOODS += [
    ("foodBread", "foodBakedPotato", "foodBakedPotato", "220,170,100", "Fresh Bread",
     "A real loaf. Filling and keeps you Well Fed.", 15, 0, "buffWRWellFed"),
    ("foodChiliStew", "foodMeatStew", "foodMeatStew", "220,60,30", "Fire Chili Stew",
     "Meat and chili. Warms you to the bone: grants Warmed (frostbite immunity).", 10, 10, "buffWRWarm"),
    ("foodRiceBowl", "foodBaconAndEggs", "foodBaconAndEggs", "245,245,230", "Fish Rice Bowl",
     "Rice, fish and egg. Sharpens the senses: faster reload.", 15, 5, "buffWRFocused"),
]
RECIPES += [
    ("resourceFlour", 2, None, 10, None, [("foodCropWheat", 3)]),
    ("foodBread", 1, "campfire", 40, "toolCookingPot", [("resourceFlour", 2), ("drinkJarBoiledWater", 1)]),
    ("foodChiliStew", 1, "campfire", 60, "toolCookingPot", [("foodCropChili", 2), ("foodRawMeat", 2), ("drinkJarBoiledWater", 1)]),
    ("foodRiceBowl", 1, "campfire", 45, "toolCookingPot", [("foodCropRice", 3), ("foodRawFish", 1), ("foodEgg", 1)]),
    ("resourceCloth", 4, None, 15, None, [("foodCropCotton", 3)]),
    ("drinkJarCoffee", 1, "campfire", 30, "toolCookingPot", [("foodCropCoffeeBean", 2), ("drinkJarBoiledWater", 1)]),
    ("foodSushiPlatter", 1, "campfire", 45, "toolCookingPot", [("foodRawFish", 2), ("foodCropRice", 3), ("drinkJarBoiledWater", 1)]),
]
# starter seeds: found on infected and in sunken treasure
LOOT["wrLootCommon"] += [("plantedWheat1", "1,3", 0.12), ("plantedRice1", "1,3", 0.08), ("plantedCotton1", "1,3", 0.08),
                         ("plantedCoffeeBean1", "1,2", 0.05), ("plantedChili1", "1,3", 0.08)]

# ===========================================================================
# EXPANSION 3: survival realism + the Wasteland Field Guide
# ===========================================================================
# --- Preserved rations: long-lasting food for expeditions ----------------------
FOODS += [
    ("foodJerky", "foodCharredMeat", "foodCharredMeat", "150,70,50", "Smoked Jerky",
     "Salted, smoked strips of meat. Light, never spoils, and gives a small stamina boost. The expedition food.", 5, -5, "buffWRFishOil"),
    ("foodPemmican", "foodCharredMeat", "foodCharredMeat", "170,110,70", "Pemmican",
     "Dried meat pounded with fat and honey. One bar keeps you Well Fed for a long march.", 20, -5, "buffWRWellFed"),
    ("foodCannedFish", "foodBaconAndEggs", "foodBaconAndEggs", "160,180,200", "Canned Fish",
     "Fish sealed in brass tins. Keeps forever and hydrates a little.", 15, 10, None),
    ("foodTrailMix", "foodBakedPotato", "foodBakedPotato", "200,150,90", "Survivor Trail Mix",
     "Roasted wheat, coffee beans and honey. Fast energy: grants Focused.", 10, 0, "buffWRFocused"),
]
RECIPES += [
    ("foodJerky", 3, "campfire", 90, None, [("foodRawMeat", 3), ("resourceSulfurRefined", 1)]),
    ("foodPemmican", 2, "campfire", 60, "toolCookingPot", [("foodJerky", 2), ("resourceAnimalFat", 1), ("foodHoney", 1)]),
    ("foodCannedFish", 2, "workbench", 30, None, [("foodGrilledFish", 2), ("resourceBrassIngot", 1)]),
    ("foodTrailMix", 2, "campfire", 30, None, [("foodCropWheat", 2), ("foodCropCoffeeBean", 1), ("foodHoney", 1)]),
]

# --- Field medicine ------------------------------------------------------------
BUFFS += [
    ("buffWRStimulant", "Adrenaline", "Pure stimulant: faster movement and stamina regeneration.", "ui_game_symbol_agility", "255,80,80", 90,
     [pe("RunSpeed", "perc_add", "0.2"), pe("WalkSpeed", "perc_add", "0.15"), pe("StaminaChangeOT", "perc_add", "1.0")]),
    ("buffWRPoultice", "Herbal Poultice", "A healing poultice slowly restores health and stops bleeding.", "ui_game_symbol_heal", "120,200,90", 60,
     [pe("HealthChangeOT", "base_add", "1"), pe("BuffResistance", "base_add", "1", "buffWRBleed")]),
]
MEDS += [
    ("medicalWRStimulant", "drugAntibiotics", "drinkJarCoffee", "255,80,80", "Combat Stimulant",
     "Coffee, chili extract and a little lithium. 90 seconds of speed and huge stamina regeneration. Use it to escape a horde.",
     "buffWRStimulant", []),
    ("medicalWRPoultice", "drugAntibiotics", "drugAntibiotics", "120,200,90", "Herbal Poultice",
     "Honey, chili and cloth. Heals over time and stops bleeding. Cheap field medicine.", "buffWRPoultice", ["buffWRBleed"]),
]
RECIPES += [
    ("medicalWRStimulant", 1, "chemistryStation", 30, None, [("foodCropCoffeeBean", 3), ("foodCropChili", 1), ("resourceLithiumRefined", 1)]),
    ("medicalWRPoultice", 2, None, 15, None, [("foodHoney", 1), ("foodCropChili", 1), ("resourceCloth", 2)]),
]


# --- Field Guide: auto-generated from everything above -------------------------
def _lines(rows, ni, di):
    return "\n".join(f"- {r[ni]}: {r[di]}" for r in rows)


_res = {r[0]: r for r in RESOURCES}
_ore_text = "\n".join(f"- {o[5]} ({', '.join(b.replace('_', ' ') for b in o[3])}): mine for {_res[o[2]][6]}." for o in ORES)
_refined = [r for r in RESOURCES if r[0].endswith("Refined") or r[0] in (
    "resourceCopperWire", "resourceWRTitaniumIngot", "resourceVoidsteel", "resourceAetheriumCore", "resourceWRBronzeIngot",
    "resourceBrassIngot", "resourceStainlessSteel", "resourceSolarPanelKit", "resourceAtomicBattery")]
_NICE = {"foodEgg": "Eggs", "resourceFeather": "Feathers", "foodRawMeat": "Raw Meat", "resourceLeather": "Leather",
         "resourceAnimalFat": "Animal Fat", "foodHoney": "Honey", "foodRawFish": "Raw Fish", "foodMilkJar": "Milk"}
_tools = [w for w in WEAPONS if w[0].startswith(("tool", "meleeTool"))]
_weap = [w for w in WEAPONS if w[0].startswith(("meleeWpn", "gun"))]
_armor = [w for w in WEAPONS if w[0].startswith("armor") and w[0].endswith("Helmet")]
_farm = "\n".join(f"- {en}: " + ("capture with a Capture Net, place it, feed it, then collect " if cap else "build it, feed it, then collect ")
                  + ", ".join(_NICE.get(i, _res[i][6] if i in _res else i) for i, c in prod) + "."
                  for (k, en, cap, prod) in FARMS)
_crops = "\n".join(f"- {c[2]}: plant in a farm plot to grow {c[1]}." for c in CROP_BLOCKS)
_zed = "\n".join(f"- {z[2]}: {ZOMBIE_DESCS[z[0]]}" for z in ZOMBIES)

GUIDE = [
    ("wrGuide01Start", "Field Guide I: Getting Started",
     "WASTELAND REBORN - HOW TO SURVIVE\n"
     "1. Craft a Fishing Rod and Fish Bait, then a Chum Pile. Place it in water and strike it for fish.\n"
     "2. Craft a Capture Net. Knock down a chicken, rabbit, boar or doe and harvest it to get a pen.\n"
     "3. Mine copper in forests and deserts. Copper wire is your first electrical tier.\n"
     "4. Progression: Copper > Iron/Steel > Titanium > Voidsteel > Aetherium.\n"
     "5. Advanced schematics drop ONLY from the new infected. Hunt them.\n"
     "6. The Behemoth roams the wasteland at night. It holds the end-game.\n"
     "7. Carry Jerky, Pemmican and Poultices on long trips."),
    ("wrGuide02Ores", "Field Guide II: Ores", "ORES (look at a vein to read its name)\n" + _ore_text),
    ("wrGuide03Metals", "Field Guide III: Metals, Alloys and Power", "REFINED MATERIALS\n" + _lines(_refined, 6, 7) +
     "\n\nSOLAR: Quartz + Silver make a Solar Panel Kit. The kit makes a Solar Cell. Solar Banks and Car Batteries are craftable too."),
    ("wrGuide04Weapons", "Field Guide IV: Weapons", "WEAPONS\n" + _lines(_weap, 4, 5)),
    ("wrGuide05Tools", "Field Guide V: Tools and Armour", "TOOLS\n" + _lines(_tools, 4, 5) +
     "\n\nARMOUR SETS (helmet, chest, gloves, boots)\n" + "\n".join(f"- {a[4].replace(' Helmet', '')}: {a[5]}" for a in _armor)),
    ("wrGuide06Ranch", "Field Guide VI: Ranching, Fishing and Farming", "RANCH\n" + _farm +
     "\nFeed: carry the feed and hit the pen with a claw hammer or nail gun.\n\nCROPS\n" + _crops +
     "\n\nFISHING: strike a Chum Pile with a rod or harpoon. Rare catches: Golden Koi and sunken treasure."),
    ("wrGuide07Food", "Field Guide VII: Cooking", "FOOD\n" + _lines(FOODS, 4, 5)),
    ("wrGuide08Medicine", "Field Guide VIII: Medicine and Conditions", "MEDICINE\n" + _lines(MEDS, 4, 5) +
     "\n\nCONDITIONS\n" + "\n".join(f"- {b[1]}: {b[2]}" for b in BUFFS)),
    ("wrGuide09Infected", "Field Guide IX: The New Infected", "THE INFECTED\n" + _zed),
]
for (gid, title, text) in GUIDE:
    RESOURCES.append((gid, "resourceRockSmall", "resourceCloth", "230,210,160", 1, 0, title, text))
    RECIPES.append((gid, 1, None, 1, None, [("resourcePlantFibers", 1)]))

# ---------------------------------------------------------------------------
# Writers
# ---------------------------------------------------------------------------

def write(name, body):
    path = os.path.join(CFG, name)
    with open(path, "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n')
        f.write("<!-- Generated by tools/build.py - edit the generator, not this file. -->\n")
        f.write(body.rstrip("\n") + "\n")
    print("wrote", os.path.relpath(path, ROOT))


def effect_group(name, lines):
    out = [f'    <effect_group name="{name}" tiered="false">'] + ["      " + l for l in lines] + ["    </effect_group>"]
    return "\n".join(out)


def item_block(name, extends, icon, tint, extra=(), groups=()):
    lines = [f'  <item name="{name}">', prop("Extends", extends), prop("CustomIcon", icon),
             prop("CustomIconTint", tint), prop("DescriptionKey", name + "Desc"), prop("CreativeMode", "Player")]
    return "\n".join(lines + list(extra) + list(groups) + ["  </item>"])


def build_items():
    p = ["  <!-- ===== Resources ===== -->"]
    for (n, ext, icon, tint, stack, val, en, desc) in RESOURCES:
        groups = [effect_group("WR Held Effect", ITEM_EFFECTS[n])] if n in ITEM_EFFECTS else []
        p.append(item_block(n, ext, icon, tint, [prop("Stacknumber", stack), prop("EconomicValue", val)], groups))
        loc(n, en); loc(n + "Desc", desc)

    p.append("  <!-- ===== Food (base nutrition inherited from the vanilla parent, bonuses added) ===== -->")
    for (n, ext, icon, tint, en, desc, food, water, buff) in FOODS:
        eff = []
        if food:
            eff.append(f'<triggered_effect trigger="onSelfPrimaryActionEnd" action="ModifyCVar" cvar="$foodAmountAdd" operation="add" value="{food}"/>')
        if water:
            eff.append(f'<triggered_effect trigger="onSelfPrimaryActionEnd" action="ModifyCVar" cvar="$waterAmountAdd" operation="add" value="{water}"/>')
        if buff:
            eff.append(f'<triggered_effect trigger="onSelfPrimaryActionEnd" action="AddBuff" buff="{buff}"/>')
        p.append(item_block(n, ext, icon, tint, [], [effect_group("WR Food Bonus", eff)] if eff else []))
        loc(n, en); loc(n + "Desc", desc)

    p.append("  <!-- ===== Medicine ===== -->")
    for (n, ext, icon, tint, en, desc, buff, cures) in MEDS:
        eff = [f'<triggered_effect trigger="onSelfPrimaryActionEnd" action="AddBuff" buff="{buff}"/>']
        eff += [f'<triggered_effect trigger="onSelfPrimaryActionEnd" action="RemoveBuff" buff="{c}"/>' for c in cures]
        extra = [prop("UnlockedBy", n + "Schematic")] if n + "Schematic" in SCHEMATICS else []
        p.append(item_block(n, ext, icon, tint, extra, [effect_group("WR Medicine", eff)]))
        loc(n, en); loc(n + "Desc", desc)

    p.append("  <!-- ===== Ammo ===== -->")
    for (n, ext, icon, tint, en, desc) in AMMO:
        extra = [prop("UnlockedBy", n + "Schematic")] if n + "Schematic" in SCHEMATICS else []
        p.append(item_block(n, ext, icon, tint, extra))
        loc(n, en); loc(n + "Desc", desc)

    p.append("  <!-- ===== Tools & Weapons ===== -->")
    for (n, ext, icon, tint, en, desc, effects, unlocked) in WEAPONS:
        extra = [prop("UnlockedBy", unlocked)] if unlocked else []
        if n in GUN_AMMO:
            extra.append('    <property class="Action0">\n      <property name="Magazine_items" value="%s"/>\n    </property>' % GUN_AMMO[n])
        p.append(item_block(n, ext, icon, tint, extra, [effect_group("WR Weapon", effects)]))
        loc(n, en); loc(n + "Desc", desc)

    p.append("  <!-- ===== Schematics ===== -->")
    names, icons = {}, {}
    for coll, ni, ii in ((WEAPONS, 4, 2), (AMMO, 4, 2), (MEDS, 4, 2), (RESOURCES, 6, 2)):
        for row in coll:
            names[row[0]] = row[ni]; icons[row[0]] = row[ii]
    for s in SCHEMATICS:
        t = SCHEMATIC_UNLOCKS[s]
        p.append("\n".join([
            f'  <item name="{s}">', prop("Extends", "schematicMaster"), prop("CreativeMode", "Player"),
            prop("CustomIcon", icons[t]), prop("Unlocks", t), prop("DescriptionKey", s + "Desc"),
            '    <effect_group tiered="false">',
            f'      <triggered_effect trigger="onSelfPrimaryActionEnd" action="ModifyCVar" cvar="{t}" operation="set" value="1"/>',
            '      <triggered_effect trigger="onSelfPrimaryActionEnd" action="GiveExp" exp="250"/>',
            "    </effect_group>", "  </item>"]))
        loc(s, names[t] + " Schematic"); loc(s + "Desc", f"Read to permanently learn how to craft the {names[t]}.")

    p.append("  <!-- ===== Sunken treasure (dropped when a chum pile breaks) ===== -->")
    p.append("\n".join([
        '  <item name="wrSunkenTreasureBag">', prop("Extends", "resourceRockSmall"), prop("CreativeMode", "Player"),
        prop("CustomIcon", "resourceCloth"), prop("CustomIconTint", "90,140,160"), prop("DescriptionKey", "wrSunkenTreasureBagDesc"),
        prop("Stacknumber", "10"),
        '    <property class="Action0">', '      <property name="Class" value="OpenBundle"/>',
        '      <property name="Delay" value="0.5"/>', '      <property name="Use_time" value="0"/>',
        '      <property name="Sound_start" value="close_garbage"/>',
        '      <property name="Create_item" value="resourceWRTitaniumIngot,resourceFishOil,ammoShotgunShell"/>',
        '      <property name="Create_item_count" value="1,3,6"/>', "    </property>", "  </item>"]))
    loc("wrSunkenTreasureBag", "Waterlogged Pouch"); loc("wrSunkenTreasureBagDesc", "Something you dragged up from the bottom. Open it.")
    write("items.xml", '<configs>\n<append xpath="/items">\n' + "\n".join(p) + "\n</append>\n</configs>")


def plant_class(next_block, minutes=None):
    """V3 rejects dotted property names (PlantGrowing.Next); use a property class block instead."""
    lines = ['    <property class="PlantGrowing">', f'      <property name="Next" value="{next_block}"/>']
    if minutes is not None:
        lines += [f'      <property name="GrowthRate" value="{minutes}"/>', '      <property name="IsRandom" value="false"/>']
    lines += ['      <property name="FertileLevel" value="0"/>', '      <property name="LightLevelGrow" value="0"/>', "    </property>"]
    return "\n".join(lines)


def build_blocks():
    res_names = {r[0]: r[6] for r in RESOURCES}
    b = ["  <!-- ===== Ores ===== -->"]
    for (n, base, drop, biomes, prob, en) in ORES:
        b.append("\n".join([
            f'  <block name="{n}">', prop("Extends", base), prop("CreativeMode", "Dev"), prop("DescriptionKey", n + "Desc"),
            f'    <drop event="Harvest" name="{drop}" count="18" tag="oreWoodHarvest"/>',
            '    <drop event="Harvest" name="resourceRockSmall" count="6" tag="oreWoodHarvest"/>',
            f'    <drop event="Destroy" name="{drop}" count="2" prob="0.5"/>', "  </block>"]))
        loc(n, en); loc(n + "Desc", f"Mine for {res_names[drop]}.")

    b.append("  <!-- ===== Fishing: place a chum pile in water and strike it with a rod or harpoon ===== -->")
    b.append("\n".join([
        '  <block name="fishChumPile">', prop("Extends", "terrGravel"), prop("CreativeMode", "Player"),
        prop("DescriptionKey", "fishChumPileDesc"), prop("MaxDamage", "400"), prop("CanPickup", "false"),
        prop("CustomIcon", "terrGravel"), prop("CustomIconTint", "160,90,80"),
        '    <drop event="Harvest" name="foodRawFish" count="6" tag="fishHarvest"/>',
        '    <drop event="Harvest" name="resourceFishBones" count="3" tag="fishHarvest"/>',
        '    <drop event="Harvest" name="foodGoldenKoi" count="1" prob="0.03" tag="fishHarvest"/>',
        '    <drop event="Destroy" name="resourceFishBones" count="1"/>',
        '    <drop event="Destroy" name="wrSunkenTreasureBag" count="1" prob="0.15"/>', "  </block>"]))
    loc("fishChumPile", "Chum Pile")
    loc("fishChumPileDesc", "Place in or beside water, then strike it with a Fishing Rod or Harpoon Spear. Each strike can reel in fish. Rare catches: Golden Koi and sunken treasure.")

    b.append("  <!-- ===== Ranch: Needs Feed -> (feed with claw hammer) -> Producing -> Ready (press E) -> Needs Feed ===== -->")
    for (key, en, capture, products) in FARMS:
        hungry, grow, ready = farm_names(key)
        b.append("\n".join([
            f'  <block name="{hungry}">', prop("Extends", "plantedMushroom1"), prop("CreativeMode", "Player"),
            prop("DescriptionKey", hungry + "Desc"),
            plant_class(hungry), prop("CanPickup", "true"),
            prop("MaxDamage", "300"),
            '    <property class="UpgradeBlock">', f'      <property name="ToBlock" value="{grow}"/>',
            f'      <property name="Item" value="{FARM_FEED[key]}"/>', '      <property name="ItemCount" value="2"/>',
            '      <property name="UpgradeHitCount" value="1"/>', "    </property>", "  </block>"]))
        b.append("\n".join([
            f'  <block name="{grow}">', prop("Extends", "plantedMushroom2"), prop("CreativeMode", "None"),
            prop("DescriptionKey", grow + "Desc"),
            plant_class(ready, FARM_MINUTES[key]), prop("MaxDamage", "300"),
            f'    <drop event="Destroy" name="{hungry}" count="1"/>', "  </block>"]))
        b.append("\n".join([
            f'  <block name="{ready}">', prop("Extends", "plantedMushroom3Harvest"), prop("CreativeMode", "None"),
            prop("DescriptionKey", ready + "Desc"), plant_class(hungry), prop("DowngradeBlock", hungry),
            '    <property class="CropsGrown">\n      <property name="BonusHarvestDivisor" value="999"/>\n    </property>',
            prop("MaxDamage", "300"),
            *[f'    <drop event="Harvest" name="{i}" count="{c}" tag="cropHarvest"/>' for i, c in products],
            f'    <drop event="Destroy" name="{hungry}" count="1"/>', "  </block>"]))
        need = {"resourceFishBait": "2 Fish Bait", "resourceFeedPellets": "2 Animal Feed",
                "foodCropChrysanthemum": "2 Chrysanthemum flowers"}[FARM_FEED[key]]
        loc(hungry, f"{en} (Empty)" if key in ("BeeBox", "FishTrap") else f"{en} (Needs Feed)")
        loc(grow, f"{en} (Producing)"); loc(ready, f"{en} (Ready)")
        loc(hungry + "Desc", f"Carry {need} and hit this with a claw hammer or nail gun to feed it. After about {FARM_MINUTES[key]} in-game minutes it is ready to collect.")
        loc(grow + "Desc", "Busy producing. Come back later.")
        loc(ready + "Desc", "Ready! Press E to collect, then feed it again.")
    b.append("  <!-- ===== Crops (inherit corn's soil/light rules) ===== -->")
    for (k, en, seed_en, crop, minutes, count) in CROP_BLOCKS:
        for stage, base, nxt in ((1, "plantedCorn1", f"planted{k}2"), (2, "plantedCorn2", f"planted{k}3Harvest")):
            name = f"planted{k}{stage}"
            b.append("\n".join([f'  <block name="{name}">', prop("Extends", base),
                                 prop("CreativeMode", "Player" if stage == 1 else "None"), prop("DescriptionKey", name + "Desc"),
                                 '    <property class="PlantGrowing">', f'      <property name="Next" value="{nxt}"/>',
                                 f'      <property name="GrowthRate" value="{minutes}"/>', "    </property>", "  </block>"]))
        h = f"planted{k}3Harvest"
        b.append("\n".join([f'  <block name="{h}">', prop("Extends", "plantedCorn3Harvest"), prop("CreativeMode", "None"),
                             prop("DescriptionKey", h + "Desc"),
                             f'    <drop event="Harvest" name="{crop}" count="{count}" tag="cropHarvest"/>',
                             f'    <drop event="Destroy" name="planted{k}1" count="1" prob="0.5"/>', "  </block>"]))
        loc(f"planted{k}1", seed_en); loc(f"planted{k}1Desc", f"Plant in a farm plot to grow {en.lower()}.")
        loc(f"planted{k}2", f"{en} (Growing)"); loc(f"planted{k}2Desc", "Growing. Needs sunlight.")
        loc(h, f"{en} (Ripe)"); loc(h + "Desc", "Ripe! Harvest it.")
    write("blocks.xml", '<configs>\n<append xpath="/blocks">\n' + "\n".join(b) + "\n</append>\n</configs>")


def build_recipes():
    r = []
    for (res, cnt, area, t, tool, ings) in RECIPES:
        a = f' craft_area="{area}"' if area else ""
        tl = f' craft_tool="{tool}"' if tool else ""
        lines = [f'  <recipe name="{res}" count="{cnt}"{a}{tl} craft_time="{t}" tags="learnable">']
        lines += [f'    <ingredient name="{i}" count="{c}"/>' for i, c in ings]
        r.append("\n".join(lines + ["  </recipe>"]))
    write("recipes.xml", '<configs>\n<append xpath="/recipes">\n' + "\n".join(r) + "\n</append>\n</configs>")


def build_buffs():
    out = []
    for (n, en, desc, icon, color, dur, effects) in BUFFS:
        out.append("\n".join([f'  <buff name="{n}" name_key="{n}" description_key="{n}Desc" icon="{icon}" icon_color="{color}">',
                              '    <stack_type value="replace"/>', f'    <duration value="{dur}"/>', "    <effect_group>"]
                             + ["      " + e for e in effects] + ["    </effect_group>", "  </buff>"]))
        loc(n, en); loc(n + "Desc", desc)
    write("buffs.xml", '<configs>\n<append xpath="/buffs">\n' + "\n".join(out) + "\n</append>\n</configs>")


def build_entities():
    out = ["<configs>", '<append xpath="/entity_classes">']
    for z in ZOMBIES:
        out.append("\n".join([f'  <entity_class name="EntityLootContainer_{z[0]}" extends="EntityLootContainerStrong">',
                              prop("LootListAlive", z[8]), prop("LootListOnDeath", z[8]), "  </entity_class>"]))
    for (n, ext, en, hp, dmg, spd, xp, extra, lootlist, groups) in ZOMBIES:
        eff = [pe("HealthMax", "perc_add", hp)]
        if dmg:
            eff.append(pe("EntityDamage", "perc_add", dmg))
        if spd:
            eff += [pe("WalkSpeed", "perc_add", spd), pe("RunSpeed", "perc_add", spd)]
        out.append("\n".join([f'  <entity_class name="{n}" extends="{ext}">', prop("ExperienceGain", xp),
                              prop("LootDropProb", "1" if n == "zombieBehemoth" else "0.35"),
                              prop("LootDropEntityClass", f"EntityLootContainer_{n}"),
                              effect_group("WR Mutation", eff + extra), "  </entity_class>"]))
        loc(n, en); loc(n + "Desc", ZOMBIE_DESCS[n])
    out.append("</append>")
    out.append("<!-- Taming: knock an animal down, then harvest it with a Capture Net to get its pen block -->")
    for (key, en, capture, products) in FARMS:
        if capture:
            out.append(f"<append xpath=\"/entity_classes/entity_class[@name='{capture}']\">\n"
                       f'  <drop event="Harvest" name="{farm_names(key)[0]}" count="1" tag="captureHarvest"/>\n</append>')
    out.append("</configs>")
    write("entityclasses.xml", "\n".join(out))


def build_entitygroups():
    by_group = {}
    for z in ZOMBIES:
        for g in z[9]:
            by_group.setdefault(g, []).append(z[0])
    out = ["<configs>", "<!-- Missing group names on a given game version only log a warning; nothing breaks. -->"]
    for g, zs in sorted(by_group.items()):
        lines = "\n".join(f"{z}, {ZOMBIE_SPAWN_WEIGHT.get(z, 0.3)}" for z in zs)
        out.append(f"<csv xpath=\"/entitygroups/entitygroup[@name='{g}']/text()\" delim=\"\\n\" op=\"add\">\n{lines}\n</csv>")
    out.append("</configs>")
    write("entitygroups.xml", "\n".join(out))


def build_loot():
    out = ["<configs>", '<append xpath="/lootcontainers">']
    for g, items in LOOT.items():
        out.append(f'  <lootgroup name="{g}Group" count="1,3">')
        out += [f'    <item name="{i}" count="{c}" prob="{pr}"/>' for (i, c, pr) in items]
        out.append("  </lootgroup>")
    for g in LOOT:
        out.append(f'  <lootcontainer name="{g}" count="1" size="6,3" sound_open="UseActions/open_backpack" '
                   f'sound_close="UseActions/close_backpack" loot_quality_template="qualBaseTemplate">\n'
                   f'    <item group="{g}Group"/>\n  </lootcontainer>')
    out.append("</append>")
    out.append("<append xpath=\"/lootcontainers/lootgroup[@name='groupBirdnest']\">\n"
               '  <item name="resourceWRQueenBee" count="1" prob="0.03"/>\n</append>')
    out.append("</configs>")
    write("loot.xml", "\n".join(out))


def build_biomes():
    out = ["<configs>"]
    for (n, base, drop, biomes, prob, en) in ORES:
        for bio in biomes:
            out.append(f"<append xpath=\"/worldgeneration/biomes/biome[@name='{bio}']/layers/layer[resource]\">\n"
                       f'  <resource blockname="{n}" prob="{prob}" rwgGenerationType="all"/>\n</append>')
    out.append("</configs>")
    write("biomes.xml", "\n".join(out))


def build_localization():
    path = os.path.join(CFG, "Localization.txt")
    seen = set()
    with open(path, "w", encoding="utf-8") as f:
        f.write("Key,File,Type,UsedInMainMenu,NoTranslate,english\n")
        for k, v in LOC:
            if k in seen:
                continue
            seen.add(k)
            v = v.replace(chr(34), chr(34) * 2).replace("\n", "\\n")
            f.write(f'{k},WastelandReborn,Item,,,"{v}"\n')
    print("wrote", os.path.relpath(path, ROOT), f"({len(seen)} keys)")


def main():
    os.makedirs(CFG, exist_ok=True)
    build_items()
    build_blocks()
    build_recipes()
    build_buffs()
    build_entities()
    build_entitygroups()
    build_loot()
    build_biomes()
    build_localization()


if __name__ == "__main__":
    main()
