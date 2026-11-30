# Wasteland Reborn: Worker Robots. Build on the player's PC

New mod `Mods\WastelandReborn_Robots` (Harmony C# + XML). Game V3.x, EAC off. Depends on `WastelandReborn`
(uses its metals). Quality bar: **no glitches, no item loss, no errors in the log, good-looking robots.**

## 1. Architecture (this is what makes it glitch-free)
- **Logic = a server-side job system**, not pathfinding. Each robot is a record (id, tier, job chip, source
  block pos, destination block pos, cargo, battery, owner) saved with the world (persist to a file in the
  save folder, e.g. `WastelandReborn_Robots.json`, written atomically: write temp file then rename).
- Every job cycle moves items directly between the linked TileEntities (containers, forges, workstations)
  through the game's own inventory APIs, with proper locking and change notification so open UIs update and
  multiplayer clients stay in sync. Run jobs only on the server/host.
- **Visuals = a robot entity that flies along a smooth path** (lerp plus a small bobbing motion) from the dock to the
  source, then the destination, then back, timed to the job. It is cosmetic: it has no collision with the
  player, cannot get stuck, and if it is unloaded or blocked it teleports back to the dock. Items are never
  carried "inside" the visual entity, so nothing can be lost if it despawns.
- **Item safety:** a transfer is all-or-nothing per stack. If the destination is full, the stack stays in the
  robot's cargo (saved) and is retried; cargo is shown in `wrrobots` and can be emptied by pressing E on the dock.
- Only run jobs while the dock's chunk is loaded. On reload, catch up at most 10 missed cycles.

## 2. Looks
- Base the visual robot on the **vanilla drone (the V1+ junk drone companion)**, or another vanilla hovering
  robot entity/model present in V3. Inspect `entityclasses.xml` for the drone's model and reuse it.
- Tint per tier: Mk1 bronze (205,127,50), Mk2 steel blue (170,200,230), Mk3 glowing green (60,255,200).
  Add a small light on Mk3. Name tags above the robot: "Robot #2 · Haul · 64%".
- Hover idle animation on the dock; a soft particle trail while working. Use existing vanilla particle
  effects and sounds (servo/drone hum) only, so nothing is missing at runtime.
- The dock reuses a vanilla machine/workstation model (e.g. a generator or workbench shape), tinted.

## 3. Blocks and items (XML; verify EVERY vanilla name against Data\Config)
| Name | Recipe (workbench) | Purpose |
|---|---|---|
| `wrRobotDock` (block, needs power) | 10 resourceStainlessSteel, 8 resourceElectricParts, 4 resourceRareEarthRefined, 1 resourceSolarPanelKit | Home of up to 4 robots; recharges them |
| `wrRobotMk1` | 6 resourceBronzeIngot, 4 resourceElectricParts, 2 resourceLithiumRefined | Cargo 2 stacks · range 15 m · 1 job / 60 s · battery 20 jobs |
| `wrRobotMk2` | 1 wrRobotMk1, 6 resourceStainlessSteel, 4 resourceLithiumRefined, 2 resourceCobaltRefined | Cargo 4 · 30 m · 1 / 30 s · 50 jobs |
| `wrRobotMk3` | 1 wrRobotMk2, 4 resourceTungstenRefined, 2 resourcePlatinumRefined, 1 resourceAtomicBattery | Cargo 8 · 60 m · 1 / 10 s · no recharge |
| `wrRobotLinker` (tool) | 2 resourceCopperWire, 1 resourceElectricParts | Programs robots |
| `wrRobotChipHarvest` / `Forge` / `Haul` / `Farm` | 2 resourceSilverRefined + 1 resourceElectricParts | Sets a robot's job |
WastelandReborn names above were renamed on this PC for conflicts (e.g. `resourceWRBronzeIngot`,
`resourceWRTitaniumIngot`): use the names that actually exist now in `Mods\WastelandReborn\Config\items.xml`.
Upgrading Mk1 -> Mk2 -> Mk3 keeps the robot's program and number.

## 4. Programming (you choose where each robot goes and what it does)
1. Place a robot item on a powered dock: it gets a number (#1, #2, ...).
2. Hold the **Robot Linker**, press E on the robot: it becomes selected ("Selected Robot #2 · Mk2").
3. Insert a **job chip** (dock UI or E with the chip in hand).
4. With the Linker, hit the **source** block, then the **destination** block. Linked blocks briefly glow green.
5. Right-click with the Linker to clear. Console: `wrrobots` (list everything), `wrrobots test` (force one
   cycle for all robots; for testing).

## 5. Jobs
| Chip | Behaviour |
|---|---|
| **Harvest** | Harvests ripe crops (`planted*3Harvest`, including WastelandReborn crops) and ready pens/bee boxes/fish traps (`farm*Ready`) within range of the source point; puts products in the destination chest; replants crops with seeds from that chest if present. |
| **Forge** | Source = storage chest, destination = forge/workstation. Keeps fuel slots topped up (wood/coal from the chest), feeds ore/inputs found in the chest, and carries finished output back to the chest. |
| **Haul** | Moves items from source to destination; optional filter: one sample item placed in the robot's filter slot. |
| **Farm** | Feeds hungry pens (`farm*Hungry`, `fishTrapEmpty`, `farmBeeBoxEmpty`) in range using feed from the source chest (same effect as the claw-hammer upgrade). |

Battery: Mk1/Mk2 return to the dock at 20% and recharge (dock needs power). Robots ignore zombies and cannot
be damaged (keeps it glitch-free); balance comes from cost, range and the power requirement.
Limits: 4 robots per dock, 3 docks per land claim.

## 6. Quality gate (must all pass before telling the player it's done)
1. `Check-V3.ps1 -Mod WastelandReborn_Robots` = PASS; the game loads with **zero** ERR/EXC from this mod.
2. Creative test world, with the log watched during the test:
   - Haul: chest A -> chest B moves items; when B is full, nothing is lost and cargo shows in `wrrobots`.
   - Forge: a forge stays fuelled and smelting; ingots return to the chest.
   - Harvest: ripe corn and a ready chicken coop are collected, and corn is replanted.
   - Farm: a hungry coop gets fed.
   - Upgrade Mk1 -> Mk2 keeps the program; save, quit, reload: robots, programs and cargo persist.
   - 4 robots working at once for 10 in-game minutes: no stutter, no errors, the visual robots never get stuck.
3. Add a Field Guide chapter "X: Worker Robots" (localization) explaining everything above.
