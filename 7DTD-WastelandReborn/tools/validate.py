#!/usr/bin/env python3
"""Static checks for Wasteland Reborn: well-formed XML and no dangling names.

Every name the mod references must be either defined by the mod itself or listed
in VANILLA below (names that ship with 7 Days to Die V1.x/V2.x)."""
import csv, glob, os, re, sys
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VANILLA = set("""
resourceRockSmall resourceElectricParts resourceForgedSteel resourceForgedIron resourceCoal resourceCrushedSand resourceBone
resourceAnimalFat resourceScrapPolymers resourceAcid resourceYuccaFibers resourceWood resourceFeather resourceScrapIron
resourcePlantFibers resourceSpring resourceLeather resourceDuctTape resourceMechanicalParts resourceGunPowder resourceCloth
foodCropCorn foodRottingFlesh foodHoney foodRawMeat foodGrilledMeat foodMeatStew foodBaconAndEggs foodBakedPotato
drinkJarBoiledWater foodCharredMeat foodEgg foodCropPotato foodCropChrysanthemum drinkJarCoffee
drugAntibiotics medicalFirstAidKit ammoShotgunShell ammo762mmBulletAP schematicMaster
meleeWpnBladeT1HuntingKnife meleeWpnClubT1BaseballBat meleeToolPickT2SteelPickaxe meleeWpnSpearT1IronSpear
meleeWpnSledgeT3SteelSledgehammer meleeToolAxeT2SteelAxe meleeWpnKnucklesT3SteelKnuckles meleeWpnBladeT3Machete
gunHandgunT2Magnum44 gunShotgunT2PumpShotgun gunRifleT3SniperRifle gunBowT3CompoundBow gunMGT3M60
terrOreLead terrOreIron terrOreCoal terrOrePotassiumNitrate terrGravel plantedMushroom1 plantedMushroom2 plantedMushroom3Harvest
workbench chemistryStation campfire toolCookingPot toolCookingGrill
zombieMoeRadiated zombieSoldierRadiated zombieFatCopRadiated zombieSoldierFeral zombieNurseFeral zombieWightRadiated
zombieSpiderRadiated zombieUtilityWorker zombieFatHawaiianRadiated EntityLootContainerStrong
animalChicken animalRabbit animalBoar animalDoe
buffInjuryInfection01 buffInjuryInfection02 plantedCorn1 armorMinerHelmet armorMinerOutfit armorMinerGloves armorMinerBoots armorRaiderHelmet armorRaiderOutfit armorRaiderGloves armorRaiderBoots armorAssassinHelmet armorAssassinOutfit armorAssassinGloves armorAssassinBoots plantedCorn2 plantedCorn3Harvest cntCardboardBox casinoCoin solarCell solarbank carBattery resourcePotassiumNitratePowder qualBaseTemplate groupBirdnest
""".split())

errors = []
lootnames = set()
defined, refs = set(), []  # refs: (name, where)

for path in glob.glob(os.path.join(ROOT, "Mods", "*", "**", "*.xml"), recursive=True):
    rel = os.path.relpath(path, ROOT)
    try:
        tree = ET.parse(path)
    except ET.ParseError as e:
        errors.append(f"{rel}: XML parse error {e}")
        continue
    for el in tree.iter():
        tag, a = el.tag, el.attrib
        is_def_item = tag == "item" and el.find("property") is not None
        if (is_def_item or tag in ("block", "buff", "entity_class", "lootgroup", "lootcontainer")) and "name" in a:
            defined.add(a["name"])
            if tag in ("lootgroup", "lootcontainer"):
                lootnames.add(a["name"])
        if tag == "recipe":
            refs.append((a["name"], rel + " recipe result"))
            for k in ("craft_area", "craft_tool"):
                if k in a: refs.append((a[k], rel + " " + k))
        if tag in ("ingredient", "drop") or (tag == "item" and el.find("property") is None and "name" in a and "count" in a):
            refs.append((a["name"], f"{rel} {tag}"))
        if tag == "item" and "group" in a:
            refs.append((a["group"], rel + " loot group"))
        if tag == "resource":
            refs.append((a["blockname"], rel + " biome resource"))
        if tag == "entity_class" and "extends" in a:
            refs.append((a["extends"], rel + " extends"))
        if tag in ("buff",) or tag == "triggered_effect":
            if "buff" in a: refs.append((a["buff"], rel + " buff ref"))
        if tag == "property" and a.get("name") in ("Extends", "UnlockedBy", "Unlocks", "Magazine_items", "LootDropEntityClass",
                                                   "LootListAlive", "PlantGrowing.Next", "DowngradeBlock", "ToBlock", "Item"):
            refs.append((a["value"], f"{rel} property {a['name']}"))
        if tag == "property" and a.get("name") == "Create_item":
            for v in a["value"].split(","): refs.append((v, rel + " Create_item"))
        if tag == "passive_effect" and a.get("name") == "BuffResistance":
            for v in a.get("tags", "").split(","): refs.append((v, rel + " BuffResistance"))
    # entity group csv lines
    for el in tree.iter("csv"):
        for line in (el.text or "").strip().splitlines():
            refs.append((line.split(",")[0].strip(), rel + " entitygroup"))
    for el in tree.iter("append"):
        m = re.search(r"@name='([^']+)'", el.get("xpath", ""))
        if m: refs.append((m.group(1), rel + " xpath target"))

known = defined | VANILLA | {"zombieTemplateMale", "playerMale"}
groups_ok = {"ZombiesAll", "ZombiesNight", "ZombiesWasteland", "ZombiesWastelandNight", "ZombiesBurntForest", "SnowZombies",
             "snow", "desert", "wasteland", "burnt_forest", "pine_forest"}
for name, where in refs:
    if name not in known and name not in groups_ok:
        errors.append(f"unknown name '{name}' ({where})")

# V3 rules: no dotted property names; passive effects limited to names checked against vanilla
KNOWN_EFFECTS = set("""HealthMax HealthChangeOT StaminaMax StaminaChangeOT WalkSpeed RunSpeed JumpStrength EntityDamage BlockDamage
HarvestCount ReloadSpeedMultiplier DegradationMax CarryCapacity BuffResistance HypothermalResist PhysicalDamageResist""".split())
for path in glob.glob(os.path.join(ROOT, "Mods", "*", "Config", "*.xml")):
    for el in ET.parse(path).iter():
        if el.tag == "property" and el.get("name") == "Class" and el.get("value") == "Loot":
            errors.append(f"{os.path.relpath(path, ROOT)}: Class=Loot does not exist in V3 (use CompositeFeatures/TEFeatureStorage LootList)")
        if el.tag == "property" and "." in el.get("name", ""):
            errors.append(f"{os.path.relpath(path, ROOT)}: dotted property name '{el.get('name')}' (rejected by V3)")
        if el.tag == "passive_effect" and el.get("name") not in KNOWN_EFFECTS:
            errors.append(f"{os.path.relpath(path, ROOT)}: unverified passive effect '{el.get('name')}'")

# localization coverage: every mod-defined item/block/buff/entity needs a key
lockeys = set()
for p in glob.glob(os.path.join(ROOT, "Mods", "*", "Config", "Localization.txt")):
    with open(p, encoding="utf-8") as f:
        rows = list(csv.reader(f))
    if rows[0][:6] != ["Key", "File", "Type", "UsedInMainMenu", "NoTranslate", "english"]:
        errors.append(f"{p}: bad localization header")
    for r in rows[1:]:
        if len(r) != 6: errors.append(f"localization row has {len(r)} columns: {r[:1]}")
        lockeys.add(r[0])
for n in defined:
    if n in lootnames or n.startswith(("EntityLootContainer_", "wrLoot")):
        continue
    if n not in lockeys: errors.append(f"missing localization for '{n}'")
    if n + "Desc" not in lockeys: errors.append(f"missing localization for '{n}Desc'")

print(f"defined names: {len(defined)}, references checked: {len(refs)}, localization keys: {len(lockeys)}")
if errors:
    print("\n".join(sorted(set(errors))))
    sys.exit(1)
print("OK - no errors")
