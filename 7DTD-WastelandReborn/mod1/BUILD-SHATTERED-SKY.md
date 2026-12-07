# The Shattered Sky: dynamic world events (build on the host PC)

New mod `Mods\WastelandReborn_ShatteredSky` (Harmony C# + XML). Game V3.x, EAC off, multiplayer-safe.
Depends on WastelandReborn and WastelandReborn_Arsenal (uses their items, buffs and infected).
Goal: the world stops being static. Every few days something happens to the whole server at once.

## 0. Engine rules (glitch-free, multiplayer-safe)
- All event logic runs on the server/host only; clients just receive messages, buffs and spawned entities.
- One event at a time. Never during a Blood Moon. Never in the first 3 in-game days of a world.
- Schedule: roll once per in-game day at 08:00 and 20:00; base 25% chance, +5% per day since the last event,
  capped at 70%. Save the schedule state with the world (atomic write).
- Every event: a server-wide warning 60 s before (big centred text + a sound already in vanilla), an "event
  started" message, and an "event over" message with the reward summary.
- Console commands for testing (admin only): `sky list`, `sky start <event>`, `sky stop`, `sky next`.
- Every entity spawned by an event is tracked and despawned when the event ends if still alive (no build-up).
- Before finishing: zero ERR/EXC in the log, Check-V3 PASS on this mod, and every event tested once with
  `sky start`, alone and with 2 players.

## 1. Meteor Shower ("Something is falling from the sky...")
- 3–6 meteors land at random points 80–400 m from players over 2 minutes, with a fire/explosion effect
  already in vanilla. Each impact makes a small crater (remove terrain in a 3–5 block radius, never inside a
  land-claim or player-built block, never in a trader area).
- Each crater contains 4–8 `terrOreMeteorite` blocks and 1–2 `terrOreAetherium` (10% chance), and spawns
  2–4 radiated infected (WastelandReborn `zombieAshWalker` / `zombieVoidWight`) that guard it.
- Map markers for each crater for 30 minutes.

## 2. Radiation Storm ("Get inside. Now.")
- Duration 6 in-game minutes. Sky tint green (weather/fog override), static sound.
- Players outdoors (no block above within 8 blocks) get `buffWRPlague` refreshed every 10 s and lose 2 HP/s.
  Indoors = safe. A Lead-Lined armour piece halves the damage; the Gas Mask (Arsenal) gives full immunity.
- After the storm: 30% of the infected that were outside become their radiated variant (or get +50% HP for
  the rest of the night if no variant exists).

## 3. Eclipse ("The sun goes dark")
- Daytime event, 1 in-game hour: darken the sky as at night. Zombies behave as at night (run).
- Reward: everything killed during the eclipse drops +1 Bronze Bounty Token (`wrBountyBronze`).

## 4. The Hunt ("<Player> has been marked.")
- Multiplayer only (2+ players online). One random player is marked for 5 in-game minutes: a visible marker
  buff on them, and every infected within 60 m targets them.
- If the marked player survives: 1 `wrMysteryBox` + 3 `wrBountySilver`. Teammates who killed an infected
  that was chasing the marked player get 1 `wrBountyBronze` each.
- If they die: the mark passes to the nearest other player for the remaining time.

## 5. Aurora Night ("The sky is singing")
- Night event, calm: no extra infected. Coloured sky (aurora-like fog/light colour shift).
- 6–10 glowing `terrOreAetherium` clusters appear on the surface within 300 m of players for the night only
  (despawn at dawn if not mined). Mining them is the only surface source of Aetherium.

## 6. Blood Fog ("Something moves in the fog")
- 8 in-game minutes of thick red fog (view distance drops sharply).
- Spawns 8–15 `zombieHuskSprinter` around players in waves. Survivors get Night Hunter Tonic (`wrElixirNightHunter`).

## 7. The Fallen Titan (rare, 1 in 10 events after day 21)
- A random Arsenal boss (`zombieBossFrostQueen`, `zombieBossInferno`, `zombieBossVoidStalker`,
  `zombieBossMatriarch`, `zombieBossWarlord`) crashes down in a meteor 200–500 m away with a server-wide
  announcement and a map marker. It despawns at dawn if not killed. Its normal loot applies.

## 8. Player-facing items (XML; verify every vanilla name in Data\Config)
| Item | Recipe | Purpose |
|---|---|---|
| `wrSkyRadio` (block) | workbench: 4 resourceCopperWire, 2 resourceElectricParts, 1 resourceSilverRefined | When placed and powered, warns of the next event 1 in-game hour early (message to everyone near it) |
| `wrStormShelterKit` | workbench: 6 resourceStainlessSteel, 4 resourceForgedIron | Places a 3x3x3 instant shelter that counts as "indoors" for the Radiation Storm |
| `wrMeteorTracker` (tool) | workbench: 2 resourceQuartzRefined, 2 resourceElectricParts | While held during a Meteor Shower, shows the distance and direction to the nearest crater |

## 9. Field Guide chapter
Add "Field Guide XI: The Shattered Sky" (localization) describing every event, what to do, and the rewards.
