#!/usr/bin/env python3
"""Builds the player guide (HTML) for every Wasteland Reborn mod from the same data the mods are built from.

    python3 tools/build_guide.py [output.html]
"""
import html
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build as B          # noqa: E402
import build_arsenal as A  # noqa: E402

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(B.ROOT, "WastelandReborn-Guide.html")
E = html.escape

# ---- display names for every id (mod data first, vanilla ids prettified) ----
NAMES = {}
for r in B.RESOURCES: NAMES[r[0]] = r[6]
for f in B.FOODS: NAMES[f[0]] = f[4]
for w in B.WEAPONS: NAMES[w[0]] = w[4]
for a in B.AMMO: NAMES[a[0]] = a[4]
for m in B.MEDS: NAMES[m[0]] = m[4]
for o in B.ORES: NAMES[o[0]] = o[5]
for c in B.CROP_BLOCKS: NAMES[f"planted{c[0]}1"] = c[2]
for s in B.SCHEMATICS: NAMES[s] = NAMES.get(B.SCHEMATIC_UNLOCKS[s], s) + " Schematic"
NAMES.update({"fishChumPile": "Chum Pile", "fishTrapEmpty": "Fish Trap", "farmBeeBoxEmpty": "Bee Box",
              "wrSunkenTreasureBag": "Waterlogged Pouch"})
for k, en, cap, prod in B.FARMS:
    NAMES[B.farm_names(k)[0]] = en
for t in A.TOKENS: NAMES[t[0]] = t[1]
for g in A.GEMS: NAMES[g[0]] = g[1]
for s in A.SPECIALS: NAMES[s[0]] = s[6]
for c in A.CONSUMABLES: NAMES[c[0]] = c[4]
for l in A.LEGENDARIES: NAMES[l[0]] = l[3]
for c in A.CACHES: NAMES[c[0]] = c[1]
NAMES["wrMysteryBox"] = "Mystery Box"
VANILLA = {"drinkJarBoiledWater": "Boiled Water", "drinkJarCoffee": "Coffee", "foodCropCorn": "Corn",
           "foodCropPotato": "Potato", "foodCropChrysanthemum": "Chrysanthemum", "foodRottingFlesh": "Rotting Flesh",
           "resourceYuccaFibers": "Yucca Fibers", "resourcePlantFibers": "Plant Fibers", "medicalFirstAidKit": "First Aid Kit",
           "drugAntibiotics": "Antibiotics", "resourceGunPowder": "Gun Powder", "ammo762mmBulletAP": "7.62mm AP Ammo",
           "ammoShotgunShell": "Shotgun Shell", "casinoCoin": "Dukes", "solarCell": "Solar Cell", "solarbank": "Solar Bank",
           "carBattery": "Car Battery", "foodRawMeat": "Raw Meat", "foodEgg": "Egg", "foodHoney": "Honey"}
NAMES.update(VANILLA)


def nm(i):
    if i in NAMES:
        return NAMES[i]
    s = re.sub(r"^(resource|food|drink|medical|ammo|tool|melee(Wpn|Tool)?|gun)", "", i)
    return re.sub(r"(?<!^)(?=[A-Z])", " ", s).strip() or i


STATION = {None: "Backpack", "workbench": "Workbench", "chemistryStation": "Chemistry Station", "campfire": "Campfire"}
RECIPES = {}
for r in B.RECIPES + A.RECIPES:
    RECIPES.setdefault(r[0], []).append(r)


def recipe(i):
    out = []
    for (res, cnt, area, t, tool, ings) in RECIPES.get(i, []):
        where = STATION.get(area, area) + (f" + {nm(tool)}" if tool else "")
        out.append(f"{where}: " + ", ".join(f"{c} {nm(n)}" for n, c in ings) + (f" → {cnt}" if cnt > 1 else ""))
    return out


def card(i, title, desc, extra=""):
    rs = recipe(i)
    r = "".join(f'<div class="rec">{E(x)}</div>' for x in rs)
    return (f'<article class="item" data-s="{E((title + " " + desc + " " + i).lower())}">'
            f'<h4>{E(title)}</h4><p>{E(desc)}</p>{extra}{r}<code>{E(i)}</code></article>')


def section(sid, title, intro, cards):
    return (f'<section id="{sid}"><h2>{E(title)}</h2>' + (f'<p class="intro">{intro}</p>' if intro else "")
            + '<div class="grid">' + "".join(cards) + "</div></section>")


S = []
S.append('<section id="start"><h2>Start here</h2><div class="prose">'
         "<p><b>Wasteland Reborn</b> is a set of mods for 7 Days to Die V3. Everyone on the server needs the exact same mod pack, "
         "with <b>EAC turned off</b>, and you must start a <b>new world</b>.</p>"
         "<p><b>Progression:</b> Copper → Iron/Steel (vanilla) → Titanium → Voidsteel → Aetherium. Advanced schematics, "
         "bounty tokens and boss trophies drop only from the new infected, so you have to hunt them.</p>"
         "<p><b>In-game help:</b> craft the free <b>Field Guide</b> books (1 plant fibre each, from your backpack) for the same information inside the game.</p>"
         "<p><b>Creative / testing:</b> press F1, type <code>cm</code>, then press U to open the creative menu and search by the names on this page. "
         "Spawn a boss with <code>spawnentity 0 zombieBossFrostQueen</code>. Give items with <code>giveself &lt;id&gt; 1 &lt;count&gt;</code>.</p>"
         "</div></section>")

S.append(section("ores", "Ores", "Look at a vein to read its name. New ores only appear in newly generated worlds.",
                 [card(o[2], o[5], f"Biomes: {', '.join(b.replace('_', ' ') for b in o[3])}. Mine it for {nm(o[2])}.") for o in B.ORES]))
crop_items = {c[3] for c in B.CROP_BLOCKS}
refined = [r for r in B.RESOURCES if not r[0].endswith("Ore") and not r[0].startswith("wrGuide") and r[0] not in crop_items]
S.append(section("materials", "Materials, alloys and power", "Refined metals, components and the solar/battery chain.",
                 [card(r[0], r[6], r[7]) for r in refined] + [card(i, nm(i), "Vanilla power item, now craftable.") for i in ("solarCell", "solarbank", "carBattery")]))
weap = [w for w in B.WEAPONS if not w[0].startswith("armor")]
S.append(section("weapons", "Weapons and tools", "Most advanced weapons need a schematic, which drops from the new infected.",
                 [card(w[0], w[4], w[5]) for w in weap] + [card(a[0], a[4], a[5]) for a in B.AMMO]))
armor = [w for w in B.WEAPONS if w[0].startswith("armor")]
S.append(section("armour", "Armour sets", "Helmet, chest, gloves and boots for each set. Bonuses stack per piece.",
                 [card(w[0], w[4], w[5]) for w in armor]))
farm = [card(B.farm_names(k)[0], en, ("Capture with a Capture Net, place it, " if cap else "Build it, place it, ")
             + f"feed it ({nm(B.FARM_FEED[k])}) by hitting it with a claw hammer, wait about {B.FARM_MINUTES[k]} minutes, then press E to collect "
             + ", ".join(nm(i) for i, c in prod) + ".") for k, en, cap, prod in B.FARMS]
farm += [card("fishChumPile", "Chum Pile", "Place in or beside water and strike it with a Fishing Rod or Harpoon Spear to catch fish. Rare: Golden Koi and sunken treasure.")]
farm += [card(f"planted{c[0]}1", c[2], f"Plant in a farm plot to grow {c[1]}.") for c in B.CROP_BLOCKS]
farm += [card(c[3], nm(c[3]), "Crop. Plant the seeds to grow more.") for c in B.CROP_BLOCKS]
S.append(section("ranch", "Fishing, ranching and farming", "", farm))
S.append(section("food", "Food", "Cooked meals give a buff on top of normal nutrition.", [card(f[0], f[4], f[5]) for f in B.FOODS]))
S.append(section("medicine", "Medicine", "", [card(m[0], m[4], m[5]) for m in B.MEDS]))
zed = [f'<article class="item" data-s="{E((z[2] + " " + z[0]).lower())}"><h4>{E(z[2])}</h4><p>{E(B.ZOMBIE_DESCS[z[0]])}</p><code>{E(z[0])}</code></article>' for z in B.ZOMBIES]
zed += [f'<article class="item boss" data-s="{E((b[1] + " boss " + b[0]).lower())}"><h4>{E(b[1])} <span class="tag">Boss</span></h4><p>{E(A.BOSS_DESCS[b[0]])}</p><code>zombieBoss{E(b[0])}</code></article>' for b in A.BOSSES]
S.append(section("infected", "Infected and bosses", "Every boss drops a trophy, a Mystery Box and bounty tokens.", zed))
S.append(section("tokens", "Bounty tokens and gems", "Tokens are earned from kills and spent on the best gear. Exchange 10 Bronze = 1 Silver, 5 Silver = 1 Gold.",
                 [card(t[0], t[1], t[3]) for t in A.TOKENS] + [card(g[0], g[1], g[5]) for g in A.GEMS] +
                 [card(s[0], s[6], s[7]) for s in A.SPECIALS if s[0] != "wrMysteryBoxNote"]))
sodas = [c for c in A.CONSUMABLES if c[0].startswith("wrPerk")]
S.append(section("sodas", "Perk Sodas", "Brewed at a chemistry station. Each one gives a perk for 40 minutes.", [card(c[0], c[4], c[5]) for c in sodas]))
other = [c for c in A.CONSUMABLES if not c[0].startswith(("wrPerk", "wrRelic"))]
S.append(section("charms", "Charms, elixirs and serums", "", [card(c[0], c[4], c[5]) for c in other]))
trophy_cards = []
for b in A.BOSSES:
    k = b[0]
    ch = "".join(f'<li><b>{E(c[0].title())}:</b> {E(c[3])}. {E(c[4])}</li>' for c in A.BOSS_CHOICES[k])
    trophy_cards.append(card(b[8], b[9], f"Dropped by {b[1]}. Choose ONE thing to make from it:", f"<ul>{ch}</ul>"))
S.append(section("trophies", "Boss trophies: choose your reward", "Each trophy can become a weapon, an armour piece or a 2-hour relic. You pick one.", trophy_cards))
leg = [l for l in A.LEGENDARIES if l[0].startswith("wrLegend")]
S.append(section("legendaries", "Legendary weapons", "Each needs a Legendary Core (Gold token + Aetherium Crystal + Diamond + Aetherium Core).",
                 [card(l[0], l[3], l[4]) for l in leg]))
tiers = "".join(f'<li><b>{t}</b> {int(w * 100)}%: ' + ", ".join(E(nm(i)) for i, c in items) + "</li>" for t, w, items in A.MYSTERY_TIERS)
S.append(section("mystery", "Mystery Box and Mythic gear",
                 "Dropped by every boss (and 3% of Ironclads and Void Wights). Place it and open it: 2 random rolls.",
                 [f'<article class="item wide" data-s="mystery box odds"><h4>Odds</h4><ul>{tiers}</ul><code>wrMysteryBox</code></article>']
                 + [card(m[0], m[3], m[4]) for m in A.MYTHICS] + [card(c[0], c[1], c[3]) for c in A.CACHES]))
S.append('<section id="pc"><h2>Built on the host PC</h2><div class="prose"><p>These parts were built directly on the host PC and come with the server pack: '
         "<b>Companions</b> (tame a wolf or boar with a Companion Collar; it levels up to 10), the <b>Survivor Radio</b> (rescue survivors who become base "
         "residents), and a <b>Field of View</b> option in the video settings. Check the pack's mod list for which of them are included.</p></div></section>")

TOC = [("start", "Start"), ("ores", "Ores"), ("materials", "Materials"), ("weapons", "Weapons"), ("armour", "Armour"),
       ("ranch", "Ranch & farm"), ("food", "Food"), ("medicine", "Medicine"), ("infected", "Infected"), ("tokens", "Tokens & gems"),
       ("sodas", "Perk Sodas"), ("charms", "Charms"), ("trophies", "Trophies"), ("legendaries", "Legendaries"), ("mystery", "Mystery Box")]
count = sum(s.count('class="item') for s in S)

page = f'''<title>Wasteland Reborn Handbook</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@600;700&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400&display=swap">
<style>
/* Layout: field manual - sticky search + chapter rail, card grid per chapter */
:root {{
  --bg: #f3f1ec; --panel: #fbfaf7; --fg: #22201c; --muted: #6b655b; --line: #ddd7cc; --accent: #b4501f; --accent2: #2e6b73;
  --display: "Barlow Condensed", "Arial Narrow", sans-serif; --body: "Inter", system-ui, sans-serif; --mono: "JetBrains Mono", ui-monospace, monospace;
}}
@media (prefers-color-scheme: dark) {{ :root:not([data-theme="light"]) {{
  --bg: #16140f; --panel: #1f1c16; --fg: #ece6da; --muted: #a39b8c; --line: #343026; --accent: #e07a44; --accent2: #6fb4bd; color-scheme: dark }} }}
:root[data-theme="dark"] {{ --bg: #16140f; --panel: #1f1c16; --fg: #ece6da; --muted: #a39b8c; --line: #343026; --accent: #e07a44; --accent2: #6fb4bd; color-scheme: dark }}
body {{ background: var(--bg); color: var(--fg); font: 15px/1.55 var(--body); padding-left: max(16px, env(safe-area-inset-left, 0px)); padding-right: max(16px, env(safe-area-inset-right, 0px)); }}
body::before {{ content: ""; position: fixed; inset: 0 0 auto; height: env(safe-area-inset-top, 0px); z-index: 10; background: var(--bg); }}
.wrap {{ max-width: 1180px; margin: 0 auto; padding-block: 28px 64px; }}
header h1 {{ font: 700 clamp(2.2rem, 6vw, 3.6rem)/1 var(--display); letter-spacing: .01em; margin: 0; text-transform: uppercase; }}
header h1 span {{ color: var(--accent); }}
header p {{ color: var(--muted); margin: 8px 0 0; max-width: 65ch; }}
.bar {{ position: sticky; top: env(safe-area-inset-top, 0px); z-index: 5; background: var(--bg); padding-block: 12px; border-bottom: 1px solid var(--line); margin-top: 18px; display: flex; flex-direction: column; gap: 10px; }}
#q {{ width: 100%; box-sizing: border-box; font: 15px var(--body); padding: 10px 12px; border: 1px solid var(--line); border-radius: 6px; background: var(--panel); color: var(--fg); }}
#q:focus-visible {{ outline: 2px solid var(--accent); outline-offset: 1px; }}
nav {{ display: flex; gap: 6px; overflow-x: auto; scrollbar-width: thin; }}
nav a {{ flex: none; font: 600 .78rem var(--body); letter-spacing: .06em; text-transform: uppercase; color: var(--muted); text-decoration: none; padding: 5px 9px; border: 1px solid var(--line); border-radius: 999px; }}
nav a:hover, nav a:focus-visible {{ color: var(--accent); border-color: var(--accent); outline: none; }}
section {{ padding-top: 34px; scroll-margin-top: 120px; }}
h2 {{ font: 700 1.9rem/1.1 var(--display); text-transform: uppercase; margin: 0 0 6px; text-wrap: balance; }}
h2::before {{ content: ""; display: inline-block; width: 10px; height: 10px; background: var(--accent); margin-right: 10px; vertical-align: .18em; }}
.intro {{ color: var(--muted); margin: 0 0 14px; max-width: 70ch; }}
.prose p {{ max-width: 70ch; }}
.grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 12px; }}
.item {{ background: var(--panel); border: 1px solid var(--line); border-radius: 6px; padding: 12px 14px; min-width: 0; display: flex; flex-direction: column; gap: 6px; }}
.item.wide {{ grid-column: 1 / -1; }}
.item h4 {{ margin: 0; font: 700 1.15rem/1.2 var(--display); letter-spacing: .01em; }}
.item p {{ margin: 0; color: var(--fg); }}
.item ul {{ margin: 0; padding-left: 18px; }}
.rec {{ font-size: .84rem; color: var(--accent2); border-top: 1px dashed var(--line); padding-top: 6px; }}
.rec::before {{ content: "Craft · "; font-weight: 600; }}
code {{ font: .76rem var(--mono); color: var(--muted); word-break: break-all; margin-top: auto; }}
.prose code {{ color: var(--accent); }}
.tag {{ font: 600 .7rem var(--body); text-transform: uppercase; letter-spacing: .08em; color: var(--bg); background: var(--accent); padding: 2px 6px; border-radius: 3px; vertical-align: .2em; }}
.boss {{ border-color: var(--accent); }}
#empty {{ color: var(--muted); padding-top: 24px; }}
@media (prefers-reduced-motion: no-preference) {{ html {{ scroll-behavior: smooth; }} }}
</style>
<div class="wrap">
<header><h1>Wasteland <span>Reborn</span></h1>
<p>Every item, infected and system in the Wasteland Reborn mod pack: what it is, what it does, and how to make it. {count} entries.</p></header>
<div class="bar"><label for="q" hidden>Search</label><input id="q" type="search" placeholder="Search items, e.g. titanium, perk, frost, mystery…" autocomplete="off">
<nav>{"".join(f'<a href="#{i}">{E(t)}</a>' for i, t in TOC)}</nav></div>
{"".join(S)}
<p id="empty" hidden>Nothing matches that search.</p>
</div>
<script>
const q = document.getElementById("q"), items = [...document.querySelectorAll(".item")], secs = [...document.querySelectorAll("section")];
q.addEventListener("input", () => {{
  const t = q.value.trim().toLowerCase(); let any = false;
  items.forEach(el => {{ const hit = !t || el.dataset.s.includes(t); el.hidden = !hit; any = any || hit; }});
  secs.forEach(s => {{ const cards = s.querySelectorAll(".item"); if (cards.length) s.hidden = t && ![...cards].some(c => !c.hidden); }});
  document.getElementById("empty").hidden = any;
}});
</script>
'''
with open(OUT, "w", encoding="utf-8") as f:
    f.write(page)
print("wrote", OUT, f"({count} entries, {len(page)//1024} KB)")
