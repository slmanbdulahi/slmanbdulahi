---
name: event-production-kit
description: Creates a premium, brand-specific Event Production Kit (PDF deck plus photoreal 3D renders) for any brand. It studies the brand, hunts inspiration on Behance, Pinterest, Dribbble and the brand's own socials, proposes creative directions, then designs booths, pagoda tents, stage and LED screens, AV, VIP lounge, seating, banquet, registration and crew pages in that brand's own taste. Use it whenever the user gives a brand (logo, website, Instagram, name) and asks for event branding, booth or stand design, stage or LED design, exhibition mockups, event production kit, "do more on events", "booth tents AV stage screens VIP chairs", or event mockups for a client, even if they don't say "kit". Every brand gets its own look: never reuse a previous brand's design.
---

# Event Production Kit: creative first, machinery second

The user runs design for event brands and wants each client to get work that feels made for them: premium,
researched, with its own taste. Reusing one template with a new logo is the failure this skill exists to prevent.

So the work is two halves, in this order:
1. **Creative** (most of the thinking): understand the brand, gather real inspiration, choose a direction with the user, design a visual system from the brand's own DNA.
2. **Machinery** (scripts): 3D scenes, texture rendering, PDF printing. These only carry the design; they never set it.

## 0. Intake
Get what the user gave: logo, name, website, socials, photos, past event pictures, spec sheets, any links to boards.
Fetch the website and socials (web fetch, Apify fetch or screenshots the user sends). Save everything in `work/brand/`.
If the user pasted screenshots, read every one: they are the strongest evidence of the brand's real taste.

## 1. Brand discovery: what makes this brand itself
Read `references/research.md` (section A). Write `work/brand_dna.md`:
- What they do, for whom, where (city and culture matter for event work).
- Their visual habits today: colours as actually used (sample pixels from their posts), type, photo style, recurring shapes, layouts, tone of captions.
- The brand's own shapes and stories that a motif can grow from (logo geometry, name meaning, place, craft).
- What feels off or cheap in their current material (the user will want it fixed, not copied).

## 2. Inspiration hunt
Read `references/research.md` (section B) for the exact commands. Collect 20–40 references into `work/refs/` with
`scripts/ref_grab.py`:
- **Behance** (works through the Apify web-fetch tool; the image CDN downloads directly).
- **Pinterest** (public boards found with Apify rag-web-browser search "pinterest <query> board"; search and single pins need a login).
- **Dribbble**, award sites, and real built stands and stages in this brand's industry and region.
Search by the brand's industry, mood and materials, not only "booth design". Then `scripts/moodboard.py refs/ moodboard.jpg`
and look at it. References are for learning (composition, materials, lighting, rhythm). Never trace one, never put a
reference image in the deliverable, and keep `refs/sources.json` so the user can see where ideas came from.

## 3. Creative directions: user picks
Read `references/direction.md`. Write 2–3 distinct directions, each with a name, one-line idea, motif (grown from the
brand's DNA), palette roles, type pairing, layout system, material and lighting mood, booth archetype, stage archetype,
chair family, and 3–6 reference numbers from the moodboard. Make a small moodboard per direction (`--pick`), show them
to the user and ask which one (or which mix). This is the one place to stop and ask: it decides every page after it.
If the user says "just go", pick the strongest and say why in one line.

## 4. Design system for the chosen direction
Write `work/system/` from scratch for this brand: `style.css` (fonts, colours, type scale, the motif as CSS/SVG,
components such as the brand's own closing bar or footer), and a short `system.md`. Install fonts it needs (check `fc-list`).
Check `references/direction.md` "Sameness check" before going on.

## 5. Artwork (HTML, designed per brand)
Design each surface in `work/art/<texture>.html` with the system: booth walls, fascia, counter, valance, flags, LED
screens, podium, VIP backdrop, registration desk, media wall, confidence screen (names and sizes in
`references/machinery.md`). Design each one for its real size and viewing distance, not as a shrunk poster.
Render with `scripts/render_html.py --art work/art --out work/tex`, then look at the textures before any 3D.

## 6. 3D builds
Write `work/look.json` (materials, booth type, chairs, moods per scene: see `references/machinery.md`) from the direction.
Install Blender once: `pip install bpy` (Python 3.13). Then:
```bash
python3 scripts/event3d.py --look work/look.json --tex work/tex --out work/drafts --quality draft
python3 scripts/event3d.py --look work/look.json --tex work/tex --out work/renders --quality final   # ~40 s/scene
```
Read every draft before the final run (orientation, exposure, readable logos: the known traps are listed in
`references/machinery.md`). Run finals in the background and design the deck meanwhile.

## 7. The deck (designed per brand)
Read `references/deck.md` for the content each page must carry. The page designs come from this brand's system:
cover, dividers and spec pages should look like nothing made for a previous client. Write `work/deck.html`
(one `<section>` per 1920×1080 page), print with `scripts/html_to_pdf.py work/deck.html OUT.pdf --lite OUT_LITE.pdf --expect N`,
check with `scripts/contact_sheet.py OUT.pdf work/qa/` and read every sheet. Fix overlaps, cut-off text, wrong page numbers.

## 8. Deliver
Send the LITE PDF (phone) and full PDF (print), and the renders folder. Reply short: what was made, the chosen
direction in one line, assumptions (sizes, names, placeholders), honest limits (e.g. no AI image key, sites that blocked).
Commit to the repository only if the user works that way.

## Honest limits
- Facts about the client (stock, capacities, client names) come only from the client's own material. Standard industry sizes are fine but say they are standard.
- Real photos of people stay as they are: no generated people presented as staff or guests.
- If Behance, Pinterest or a site blocks, say which, and continue with what loaded plus the brand's own material.
