# Megacities: a world of bigger, denser cities (build on the host PC)

New mod `Mods\WastelandReborn_Megacities` (XML only: XPath patches). Game V3.x. Affects only NEWLY generated
Random Gen (RWG) worlds. It does not change Navezgane or existing saves.

## Rules (do not skip)
1. Before editing, open the vanilla files in `7 Days To Die\Data\Config` (`rwgmixer.xml`, `spawning.xml`,
   `entitygroups.xml`, `gamestages.xml`, `loot.xml`) and copy their exact V3 structure.
   Use `<set>`, `<append>` and `<csv>` XPath patches only; never replace a whole vanilla file.
2. Check that no other installed mod (especially NewGenesis7DAYS, which changes world generation) already patches
   the same rwgmixer nodes. If it does, report the overlap and propose which patch should win before changing anything.
3. After building: generate a 10K test world (seed "MegaTest"), confirm generation finishes with zero ERR/EXC
   in the log, then open the map preview and confirm there are more and larger towns. Report the town counts
   (city / town / village) before and after.

## 1. Bigger and more cities (rwgmixer.xml)
- Increase the count of the largest settlement type (city, or the V3 equivalent) by about 2x and
  allow larger city footprints (more district tiles per city), on 8K and 10K worlds.
- Increase towns by about 1.5x. Keep villages roughly the same.
- Reduce scattered wilderness POIs by about 40%, so the land between cities feels empty and dangerous.
- Keep roads connecting all cities (highways between cities, country roads to towns).
- Follow whatever V3 rules constrain placement (biome edges, radiated border); never break generation.

## 2. Cities are dangerous (spawning / entity groups / gamestages)
- In city/downtown spawn areas: about +50% infected density at night, +25% by day.
- Add the WastelandReborn infected to the downtown/city spawn groups (names as found in V3):
  `zombieHuskSprinter` 0.3, `zombieIronclad` 0.1, `zombieDeepMiner` 0.2, `zombieVoidWight` 0.05.
- Wilderness between cities: slightly fewer infected (it is empty), but more animals (wolves, bears) at night.

## 3. Cities are worth it (loot)
- Increase loot abundance for containers inside city POIs (use the V3 mechanism for POI/tier loot bonuses if
  one exists; otherwise add WastelandReborn items to the loot groups used by city POIs: `wrBountyBronze`,
  `resourceWRTitaniumIngot`, `wrPerkQuickhands`, gems at low probability).
- Tier 4–5 POIs in cities: small chance (2%) of a `wrMysteryBox`.

## 4. Field Guide
Add a line to Field Guide I (or a new XII) explaining: "Cities are bigger, richer and far more dangerous. The land
between them is empty. Travel by vehicle and never at night."

## 5. Settings to recommend to the host
When generating: World Size 10K, Towns: Many, Wilderness: Few (or the closest V3 options).
