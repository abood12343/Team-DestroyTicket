# Wasteland Reborn: Companions (#5) and Survivor Radio (#7). Build on the player's PC

Build as a new mod `Mods\WastelandReborn_Companions`. Game: 7 Days to Die **V3.x**, EAC **off**.
Uses items and blocks from `WastelandReborn` (must be installed and pass `Check-V3.ps1`).

## Step 0: Framework decision (do this first)
1. Look for **0-SCore** (open source, by sphereii; GitHub `SphereII/SphereII.Mods`, or its Nexus/7d2d mod page)
   and check whether a release supports the installed game version (V3.x). Read its docs for
   followers/pets (`EntityAliveSDX`, hire/follow/stay orders, pet commands) and NPC dialogs.
2. If a V3-compatible SCore exists: install it into `Mods`, and build both features in XML on top of it
   (no own DLL needed, or only a small one).
3. If none exists: write a Harmony C# mod (`Desktop\WRCode`, referencing `7DaysToDie_Data\Managed` DLLs).
   Keep it minimal: follow / stay / attack-nearest-zombie AI tasks for an EntityAnimal-derived class.
4. Never edit SCore's own files.

## Feature 5: Companion that levels up with you
**Taming:** craft `Companion Collar` (workbench: 4 resourceLeather, 2 resourceBronzeIngot (from WastelandReborn), 1 resourceSpring).
Use it on a **wolf** (`animalWolf`) or **zombie dog** after reducing it below 30% health. It becomes your companion.
Second variant: **Guard Boar** from a boar (tank: high HP, slow).

**Orders** (interaction menu / hotkey via SCore): Follow · Stay · Guard area · Attack my target · Fetch loot.

**Levels 1–10** (XP when the companion kills or assists; store as a cvar on the companion):
| Level | Unlock |
|---|---|
| 1 | Follows, fights zombies (base damage 15, HP 300) |
| 3 | +25% HP, howls when a zombie is within 25 m (on-screen message "Your wolf senses danger") |
| 5 | **Fetch**: once per in-game day, brings 1 random item from loot group `wrLootCommon` |
| 7 | +50% damage, hits apply `buffWRBleed` |
| 10 | **Alpha**: nearby zombies flee briefly when it howls (60 s cooldown); +100% HP total |

**Care:** feed it raw meat or `foodJerky` to heal. If it dies, it drops a `Companion Tag` you can bring to a
**Vet Station** (craftable workbench block) with 5 foodRawMeat + 1 medicalFirstAidKit to revive it at level −1.
Max 2 companions per player. Companions are saved with the world.

## Feature 7: Survivor Radio
**Block:** `Emergency Radio` (workbench: 6 resourceCopperWire, 4 resourceElectricParts, 1 resourceSolarPanelKit,
2 resourceStainlessSteel). Must be placed and powered (solar or battery).

**Behaviour:** every 2–3 in-game days at a random hour, a powered radio plays static and shows:
"SOS... survivor trapped near <direction>, <distance> m... please hurry..."
A quest marker appears (use the vanilla quest/rally-marker system or SCore quests) at a random POI 300–1200 m away.

**Rescue mission:** at the marker, a survivor NPC is surrounded by 6–15 infected (scaled by gamestage; may include
WastelandReborn infected such as `zombieHuskSprinter`, `zombieAshWalker`). Kill them within 15 in-game minutes or the
survivor dies (mission failed message).

**Reward:** the survivor walks back to your base (or teleports when you reach your land claim) and becomes a
**base resident** of one random profession:
| Profession | What they do (once per in-game day, deposit into a "Resident Chest" block next to them) |
|---|---|
| Trader | Sells items from a custom trader list (WastelandReborn schematics T1–T3, ammo, seeds) |
| Doctor | Crafts 2 `medicalWRPoultice` + 1 `medicalPlagueAntitoxin` |
| Mechanic | Crafts 5 resourceMechanicalParts + 2 resourceElectricParts |
| Farmer | Produces crops (2–4 of each WastelandReborn crop) |
| Guard | Stays at the base and fights zombies during blood moons |
Max 5 residents per base. Each resident needs 1 food item per day (from the Resident Chest) or they stop working.

## Done criteria
- `Check-V3.ps1 -Mod WastelandReborn_Companions` prints PASS (or an equivalent manual check of every name).
- Game loads with no ERR/EXC from these mods (`%APPDATA%\7DaysToDie\logs`).
- Tested in creative: tame a wolf, give orders, level it (add a test console command or set the cvar),
  place and power a radio, force a broadcast (add a console command `wrradio` for testing), complete one rescue.
- Add a Field Guide chapter "X: Companions and the Radio" (in `tools/build.py` if the generator is available,
  otherwise a 10th guide book item plus localization by hand).
