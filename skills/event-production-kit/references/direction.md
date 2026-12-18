# Creative directions and the design system

## Direction card (write 2–3, genuinely different)

```
Direction A · <name>
Idea:        one sentence a client would repeat
Grown from:  which brand DNA it builds on (logo shape, name, place, their own slogan)
Motif:       the graphic device (how it is drawn: CSS/SVG), and where it appears (walls, LED, print)
Palette:     roles, not just hexes: base / lead / support / highlight / dark stage, with ratio
Type:        headline + body (+ accent) and why they fit
Layout:      grid and rhythm (full-bleed photos? big numerals? split panels? centred calm?)
Materials:   booth frame, wall finish, floor/carpet, furniture, metals, fabric
Light/mood:  studio / warm / day / night / dusk per scene
Booth:       shell (3x2 spec) or island (platform, feature wall, tower, ring banner)
Stage:       wide LED + sides, or triple screens; truss yes/no; edge light colour
Chairs:      conference / gala / booth: chiavari | modern | stool, colours
References:  moodboard numbers + what each teaches
```

Make the directions differ in kind, not shade: e.g. one bold and graphic, one calm and material-led, one cultural or
local. Each must still be unmistakably this brand.

## Creative levers (to avoid the default look)

- **Motif sources**: the logo's own geometry (a tent peak, a wave, a letter's counter), local pattern or craft, the
  product itself, light (rays, gradients), typography as image (one giant word), photography as the hero.
- **Layout systems**: big-numeral editorial; split-screen photo/colour; centred calm with lots of air; modular tiles;
  diagonal energy; one-object-one-line (still life + short line).
- **Stand archetypes**: shell scheme dressed well; island with tower and ring banner; open lounge stand; product plinths.
- **Stage looks**: dark stage with glowing content; light stage with white set and colour accents; triple-screen
  newsroom; LED edge colour as signature.
- **Furniture**: gold chiavari (gala), white chiavari (classic), moulded modern chairs (tech/young), stools (bar/booth).

## Sameness check (before artwork, again before delivery)

Compare with the last kits made (the Maamuus example in `example-maamuus.md` is one): if a page could swap logos with a
previous client and still work, redesign it. Different motif, different layout system, different mood per scene,
different furniture. The 3D geometry may repeat; what sits on it may not.

## Design system files

`work/system/style.css`: `@font-face` or installed families, CSS variables for palette roles, type classes, motif
helpers, components (closing bar, pills, labels). `work/system/system.md`: the rules in plain words (logo zones, min
sizes on LED and print, colour ratio, what never happens). Every HTML artwork and deck page links this one CSS so the
kit stays consistent.
