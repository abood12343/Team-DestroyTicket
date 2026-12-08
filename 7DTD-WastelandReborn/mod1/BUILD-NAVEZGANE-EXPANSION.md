# Navezgane Reborn Expansion: 8K world with five new regions (build on the host PC)

Goal: grow "Navezgane Reborn" from 6K to 8K. The edited Navezgane stays whole in the centre, and a new
1024-block ring around it holds five new regions: Jungle, Swamp, Volcanic, Farmlands and Coast. Highways,
bridges, tunnels, secret military sites and new cities connect it all.

Do this AFTER BUILD-NAVEZGANE-REBORN.md sections 1-3 pass. Same rules as that file (section 0): work on a copy,
re-runnable scripts in `Desktop\WRCode\NavezganeExpansion\`, a zip backup before every step, a fly-over and a
zero ERR/EXC log after every step, and never touch `Data\Worlds\Navezgane`.

## Why 8K and not 10K
- 8K gives about 78% more land than Navezgane, which is plenty for five regions.
- 10K means a ring 2048 blocks wide. It needs much more RAM on the host, much larger saves, and slower chunk
  loading for friends. Build 8K first. Only build 10K if 8K runs well for everyone and the user asks for it.
  The scripts take the ring width as a parameter so 10K is a re-run, not a rewrite.

## 0. Feasibility tests (stop and report if any test fails)
1. Embed test. Make "Navezgane Expanded" from a copy of "Navezgane Reborn".
   - Pad every map image to 8192 so the old map sits centred: the heightmap (dtm), biomes, splat/texture maps and
     radiation.
   - Update the map size in map_info.
   - World coordinates are centred on 0. Check whether prefabs.xml, spawnpoints.xml and the water data need any
     offset: read the files and test one known POI in game.
   - Fill the ring with flat forest at the height of the old map's edge, and remove the old radiated border.
   - The test passes if the game loads, every old POI is in its place, the old border is walkable, and the
     ground is solid.
2. Custom biome test. Add ONE new biome (Jungle) in a modlet `WastelandReborn_World`:
   - Add it to biomes.xml with its own map colour.
   - Paint a patch of it into the biomes image.
   - Give it zombie and animal spawns in spawning.xml.
   - Give it ores, decorations and ground textures.
   - The test passes if zombies spawn, trees and plants appear, and there are no errors.
   - If V3 refuses a 6th biome, report it. Then use the fallback in section 1.
3. Multiplayer test. Check that a friend can join and sees the same biomes. If clients need the modlet or the
   world files, add them to the server pack.

## 0b. Move the world border out (so every new region can be explored)
The playable area must cover the whole 8K map. Nothing may still stop players at the old 6K edge.
1. Remove the old border completely:
   - Clear the radiation in the old edge band of the radiation map (set it to 0).
   - Delete any edge walls, cliffs or blocking terrain the old map has at its rim, and blend that terrain into
     the ring.
   - Check prefabs.xml and the world files for anything placed only to fence the old edge, and remove it.
2. Put the new border at the 8K edge only:
   - Use a thin radiation band of about 64-128 blocks along the new outer edge. Keep it outside the sea, the
     coast, every city and every military site.
   - Keep the vanilla world-edge behaviour, so the game still stops players at the very edge.
3. Set the world size everywhere V3 reads it: map_info, and any size or bounds field in the other world files.
   Read the files; do not guess the field names.
4. Check the installed mods (0-SCore and the rest) for any setting that limits world size, bounds or the
   playable area. Report what you find and fix it.
5. In-game map:
   - Confirm the map and minimap scroll over the full 8K area.
   - Confirm that new areas reveal as players explore them.
6. Test:
   - Start a new game.
   - From the centre, walk or fly out to each of the 4 edges and to the 4 corners.
   - Note where the radiation starts and where the hard edge is.
   - The test passes if every region is reachable, the radiation starts only in the outer band, and there is no
     falling through and no ERR/EXC in the log.
7. Have one friend do the same edge test in multiplayer.

## 1. The five regions (ring layout; adjust borders to what lies next to them on the old map)
Use vanilla blocks, plants and prefabs only, and confirm every name exists in V3 before using it. Each region gets
a biome in `WastelandReborn_World`: biomes.xml, spawning.xml entries, ore placement, and loot/gamestage
modifiers that match its danger level.

| Region | Where | Terrain and look | Content | Danger |
|---|---|---|---|---|
| Jungle | South-east corner | Dense tall trees, heavy undergrowth, ferns, tall grass, dark ground texture, light fog | Abandoned villages, hidden hideouts, wrecked camps | Medium. Fast zombies in packs; low visibility. |
| Swamp | West edge | Low, flat, wet ground; shallow water pools and channels; mud texture; thick fog | Abandoned houses near and over water, flooded roads | Medium-high. Feral and spitting zombies. |
| Volcanic | East edge, next to the old wasteland | Black rock, ash ground, steep cones and craters; fire/smoke effects; a damage zone near the craters | Abandoned factories and mines; the best ores | Very high. Strongest spawns and the best loot. |
| Farmlands | North edge | Wide flat fields, crop and dead-crop plants, fences, tree lines | Farms, villages, grain silos, barns, abandoned animal farms | Low. A good starting area. |
| Coast | South edge, with open sea along the map edge | Beaches, sand, cliffs | Harbours, piers, warehouses, an industrial dock zone | Medium. |

Honest limits (tell the user, don't fake it):
- There is no lava in 7 Days to Die. Volcanic uses black rock, fire and smoke, and a hurting zone instead.
- Vanilla has no palm trees. Jungle uses the densest vanilla trees and plants. Real palms would need a third-party
  model mod.
- The sea needs placed water. Test how V3 stores water in a fixed world before shaping the whole coast.
- Stilt houses over water and real ships have no vanilla prefabs. Use the closest vanilla POIs; ship hulls and
  stilt houses need a community prefab pack (check it is V3-compatible) or the prefab editor.

Fallback if a 6th biome is refused: build each region on the nearest vanilla biome:

| Region | Vanilla biome |
|---|---|
| Jungle | Forest |
| Swamp | Forest |
| Volcanic | Burnt forest or wasteland |
| Farmlands | Forest |
| Coast | Desert |

Then make each region different through its terrain shape, ground textures, prefabs and water. Report this before
going on.

## 2. Cities in the new regions
- One city (25-40 POIs, tier 3-5 included) or town (10-15 POIs) per region, plus 1-2 villages in Farmlands and
  Jungle.
- Rules as in the Navezgane Reborn section 1:
  - Flatten the ground under the city.
  - Lay a street grid.
  - Place no overlapping POIs.
  - Put one trader in each city.
- Names (suggested; change if wanted):

| Region | City |
|---|---|
| Farmlands | Harvest Hollow |
| Swamp | Blackwater |
| Volcanic | Cinder Peak |
| Jungle | Verdant Ruins |
| Coast | Port Saltmarsh |

## 3. Highways, bridges, tunnels
- One ring highway around the old map, plus 4-6 spokes into the old road network, so every region links to the
  centre and to its neighbours.
- Highways are wide road texture on smoothed terrain. Keep road grades gentle and cut or fill the heightmap along
  them.
- Bridges: use vanilla bridge prefabs (or build from blocks) where highways cross swamp channels, rivers and the
  coastal inlets.
- Tunnels: the heightmap cannot hold an overhang. A tunnel has to be a prefab set into a hill, so use one only
  if a fitting prefab exists or can be built. Otherwise use a deep cut (a pass) through the hill.

## 4. Secret sites and new structures
- 3-5 military sites: army camps, bunkers, walled compounds. Hide them off-road, behind hills, in the Jungle or
  the Volcanic zone. Do not mark them on the trader quest list. Give them high-tier loot and strong guards.
- Walls and iron gates around 1-2 cities and the military sites, built from vanilla steel/iron gate blocks.
- Extra warehouses and industrial lots at the Coast and around the Volcanic factories.

## 5. Spawns, ores, polish
- Spawn points: add 4-6, in Farmlands and near the old map. Never in Volcanic or Swamp.
- WastelandReborn ores by region:

| Region | Ores |
|---|---|
| Volcanic | Void, uranium, aetherium, titanium |
| Swamp | Rare earth, copper |
| Jungle | Silver, quartz |
| Coast | Tin, salt-type resources if they exist |
| Farmlands | Basic ores only |

- Performance: test 8K with the host and one friend for 30 minutes. Report RAM use and FPS before and after.

## 6. Deliverables
- `Data\Worlds\Navezgane Expanded` (8K), selectable in New Game, and the `WastelandReborn_World` modlet
  installed and passing Check-V3.
- `Desktop\WRCode\NavezganeExpansion\` with the scripts and a README. The README lists:
  - each region and its biome;
  - each city: name, position and POI count;
  - the secret sites;
  - the highway, bridge and tunnel list;
  - which honest limits applied.
- A full 8K map image (biomes plus city and road markers), saved to the Desktop.
- A rebuilt server pack if clients need the new files.
