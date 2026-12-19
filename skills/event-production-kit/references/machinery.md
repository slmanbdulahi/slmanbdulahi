# Machinery: textures, look.json, scenes and known traps

## Texture names and sizes (`render_html.py` SIZES)

| Texture | px | Real object | Used by |
|---|---|---|---|
| booth_back | 1475×1200 | 295×240 cm back wall, cut to panel_b1..3 (95 cm each) | booth (shell), expo_street |
| booth_side | 983×1200 | 195×240 cm side wall, cut to panel_s1..2 | booth (shell), expo_street |
| fascia | 2950×200 | 295×20 cm name board | shell booths |
| counter | 1000×1000 | 100×100 cm counter front | booth, av_rig desk |
| island_wall / island_side | 2400×1200 / 1300×1200 | 3.7 m and 2.2 m feature walls, 3 m high | booth (island) |
| tower | 700×3600 | 0.7×3.6 m lightbox tower | booth (island) |
| ring | 2940×210 | hanging ring banner, 10 m around × 0.7 m | booth (island) |
| valance | 2400×240 | one side of a pagoda tent eave | tents, expo_street |
| flag | 600×2000 | teardrop flag | tents, registration |
| led_main | 3200×1200 | 8×3 m LED wall (or 1920×1080 for stage.screens = triple) | stage, banquet |
| led_left / led_right | 1920×1080 | side 16:9 walls for triple layout | stage |
| led_side | 800×1600 | 1.5×3 m portrait screens | stage |
| podium | 750×1150 | lectern front | stage |
| confidence | 1920×1080 | session/TV screen | av_rig, registration |
| vip_backdrop | 2600×1000 | 6×2.3 m lounge backdrop | vip |
| desk_front | 2000×900 | registration desk front | tents, registration |
| media_wall | 2000×1200 | 4×2.4 m step-and-repeat | registration |
| speaker_grill, neutral_back, neutral_fascia | defaults made automatically | | |

Text rules that come from the real objects: nothing important across booth panel joints (every 95 cm = every
475 px on booth_back/booth_side); headline at eye level (120–180 cm); LED text at least 1/20 of screen height.

## look.json

```json
{
  "primary": "#hex", "deep": "#hex", "accent": "#hex", "dark": "#hex",
  "carpet": "#hex",
  "scenes": ["booth","expo_street","tents","stage","av_rig","vip","seating","banquet","registration"],
  "moods": {"booth": "studio", "expo_street": "day", "tents": "day", "stage": "night", "av_rig": "night",
            "vip": "warm", "seating": "studio", "banquet": "night", "registration": "studio"},
  "env": {"studio": "#ECECEC", "room": "#EDE8E1", "floor": "#BFA182", "wood_floor": true, "wall": "#EFEDEA",
          "sky": "#9CC0E6", "ground": "#A39F98", "night": "#08080A", "night_floor": "#1A1A1D"},
  "booth": {"type": "shell|island", "frame": "alu|black|white|wood|#hex", "carpet": "#hex",
            "platform": "#hex", "floor": "#hex", "edge_light": "#hex", "wall_side": "#hex", "tower_glow": 0.8,
            "counter_side": "#hex", "counter_top": "#hex"},
  "tents": {"fabric": "#FBFBFA", "flags": true, "over_booths": true},
  "stage": {"screens": "wide|triple", "truss": true, "skirt": "#hex", "deck": "#hex", "edge": "#hex",
            "wash": "#hex", "room": "#hex", "truss_color": "#hex", "podium_side": "#hex"},
  "av": {"backdrop": "#hex", "glow": "#hex", "leds": "#hex"},
  "vip": {"body": "#hex", "cushion": "#hex", "metal": "#hex", "tabletop": "#hex", "rug": "#hex"},
  "chairs": {"conference": {"type": "chiavari|modern|stool", "color": "#hex", "metal": false, "cushion": "#hex", "legs": "#hex"},
             "gala": {"type": "chiavari", "color": "#C9A24A", "metal": true},
             "booth": {"type": "stool", "color": "#hex"}},
  "banquet": {"cloth": "#hex", "runner": "#hex", "flowers": "#hex", "wall": "#hex", "festoon": true}
}
```
Every key is optional; the defaults are neutral. The direction decides them.

## Known traps (each cost a re-render once)

- **Facing**: every chair and sofa's front is −Y. Rotation 0 faces the camera. Audience rows use 180 (face the stage).
  Round-table chairs use `angle − 90`. VIP sofas facing the room use 0, side armchairs ±60.
- **Flags**: keep rotation 0 so text reads from the camera; rotated 180 the text shows mirrored.
- **Side walls**: the textured face must face into the booth (left wall rotation +90, right −90).
- **Daylight**: never use the Nishita sky or a lit cloud backdrop: the floor goes white. The `day` mood uses flat
  ambient + one sun and a backdrop invisible to light.
- **Text split across panels**: design side walls as one column per 95 cm panel.
- Draft renders take 3–6 s; read them all before finals (~40 s each at 1600×1000).

## Added in edition 2 (tested on THIS Somalia 2026)

New scenes: `trophy`, `wayfinding`, `badges`.

| Texture | Size px | Used by |
|---|---|---|
| facade | 2400 x 1200 | venue front tiled behind `tents` and `expo_street` (optional; without it the ground meets an empty sky) |
| totem_1..3 (or totem) | 800 x 2100 | `wayfinding` |
| badge_1..4 (or badge) | 1050 x 1480 | `badges`, one per role |
| lanyard | 1800 x 104 | `badges` straps |
| trophy_mark | 800 x 800, transparent | etched on the award face (`render_html.py` keeps its alpha) |
| trophy_plate | 1080 x 350 | award plinth front |
| island_wall / island_side | 1368 x 1200 / 880 x 1200 | true face sizes; the old 2:1 artwork was squashed and its left edge hid behind the side wall |

New look.json keys:
- `env.paving` true draws a stone tile ground in day scenes; `env.sun_elev`, `env.sun_az` move the sun.
- `banquet.centre` = bowl | tall (tall stand, low bloom, three lit candles); `banquet.uplight` = #hex wall washers; `banquet.festoon` now defaults to false (bulbs read as noise at render size).
- `trophy` = {shape: arch|slab, material: crystal|gold|#hex, plinth, gold, frame_x (shift the trophies right to leave room for type), lens}.
- `wayfinding` = {side, base}; `av.led_backdrop` (default true) puts led_main behind the AV rig.

Traps found: the AV key light was hard-coded pink (now `av.glow`); clear glass on a dark set renders as grey fog at draft samples, so gold or lacquer reads better for awards.

## Premium layer (edition 3: photographic look)

Turns the clean CG scenes into dressed, lit, photographic ones. Off unless look.json has `"premium": {"assets": "<cache dir>"}`; `--plain` forces it off.

1. Fetch free CC0 assets once (Poly Haven: HDRI light maps, PBR textures, plants, chandelier, sofa, vases):
   `python3 scripts/fetch_assets.py --cache <cache dir>` (~190 MB).
2. Render as usual with `event3d.py`. After each scene is built, `premium.photographic(q)` sets AgX colour, more samples (`psamples`), OIDN denoise; then `dress.DRESS[scene](L)` dresses it:
   - real floors (terrazzo, marble, paving, concrete, velvet carpet), HDRI lighting with a plain camera background,
   - plants and palms, chandeliers, linen cloth skirts with folds, place settings (charger, plate, napkin, glasses),
   - faceless stylised people (standing, seated, abaya and hijab) in brand-neutral clothing, haze and light beams on stage.
3. Finish with `python3 scripts/post.py IN_DIR OUT_DIR [--bloom .35 --vignette .22 --grain .012]` (folders, not files).

Cost: ~100-280 s per scene at final (1600x1000) on 4 cores. Two jobs in parallel share the cores; it is not faster.
Traps: people placed in front of a desk or backdrop hide the brand; check drafts and move them to the sides. Gold flower spheres read as plastic; ivory blooms read as real.
People stay stylised on purpose (no faces): say so in the deck.
