# Navezgane Reborn: the original map, with more cities and more biome regions (build on the host PC)

Goal: a modified COPY of the hand-made Navezgane map with extra towns and a richer biome layout. The original
`Data\Worlds\Navezgane` must stay untouched (Steam updates would overwrite edits there anyway).

## 0. Rules
1. Copy `7 Days To Die\Data\Worlds\Navezgane` to `7 Days To Die\Data\Worlds\Navezgane Reborn` (and keep a zip
   backup of the copy before every editing step). Rename the world inside its own map info file to "Navezgane Reborn"
   if V3 stores a name there, so it appears as a separate world in New Game.
2. First inspect the copy and list every file with its role (heightmap such as dtm.raw, biomes image, splat/
   radiation maps, prefabs.xml, spawnpoints.xml, water data, map_info). Read the V3 formats from the files
   themselves; do not guess them. Report the map size and the image resolutions before editing.
3. Write every edit as a re-runnable script in `Desktop\WRCode\NavezganeReborn\` (Python or PowerShell) so it
   can be redone if the game updates Navezgane. Never edit the original folder.
4. After each step: launch a NEW game on "Navezgane Reborn", fly over the changed areas (debug mode), confirm
   the ground is solid (no falling through), buildings sit on the ground, roads connect, and the log has zero
   ERR/EXC. Then continue.
5. Multiplayer: only the host should need the world folder (clients receive the world when joining). Confirm this
   with one friend; if V3 requires clients to have it, add it to the server pack.

## 1. More cities (prefabs.xml + terrain)
- Find 4–6 large, fairly flat, empty areas (read the heightmap; reject steep slopes across the footprint,
  water, and the radiated edge). Prefer one area per biome.
- Build each new settlement from vanilla POI prefabs (only prefabs that exist in `Data\Prefabs`):
  2 "cities" (25–40 POIs each, including several tier 3–5 buildings), 2–4 "towns" (10–15 POIs).
  Lay them out on a street grid with gaps for roads, using rotations valid for each prefab's footprint.
- Flatten the terrain under each settlement in the heightmap (smooth blend to the surroundings), add road
  surface along the streets, and connect each new settlement to the nearest existing road.
- Never overlap existing POIs, traders, or water. If V3 allows, place one trader POI in each new city.
- Name the new places (e.g. "Ashford", "Iron Hollow", "Frostgate", "Dusthaven") wherever V3 shows town names.

## 2. More biome regions (biomes image)
- Navezgane has large single biome zones. Split them into more, smaller regions so every direction has variety:
  2–3 snow pockets on high ground, desert patches in the south-west, wasteland scars around 1–2 of the new
  cities, burnt-forest belts between forest and wasteland.
- Only use biome colours that V3's biomes.xml defines (read the exact values). Soften borders (dither 6–10 pixels)
  so transitions don't look like hard lines.
- Make the splat/texture maps match the new biomes where V3 needs that (or confirm the game derives them).
- WastelandReborn ores follow biomes: copper/rare earth in forest, titanium/silver/quartz in snow and desert,
  void/uranium/aetherium in wasteland. Report which new regions will hold which ores.

## 3. Map polish
- Add 3–5 spawn points near (not inside) the new towns to spawnpoints.xml.
- Update any map-name or preview images if V3 uses them.

## 4. Deliverables
- `Data\Worlds\Navezgane Reborn`, selectable in New Game.
- `Desktop\WRCode\NavezganeReborn\` with the scripts and a README listing every new city (name, position,
  POI count) and every biome change.
- A before/after map image (the biomes image with city markers) saved to the Desktop.
