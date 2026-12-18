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
