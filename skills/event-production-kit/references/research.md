# Research: brand discovery and inspiration hunt

## A. Brand discovery

Sources, in order of weight:
1. Screenshots or photos the user sends (their feed, past events, spec sheets): the truth of how the brand looks today.
2. The brand's website: fetch the HTML (curl, or the Apify web-fetch tool if blocked). Pull logo files
   (`grep -oE 'src="[^"]*(logo|icon)[^"]*"'`), real photos, services, numbers, contacts.
3. Socials: Instagram/TikTok/LinkedIn pages rarely load for bots. Ask for screenshots when the feed matters (it usually does).

Write down, with evidence:
- **Colour as used**: sample pixels from 5+ real posts with PIL (`Image.getpixel`), not only the logo file. Brands drift.
- **Type**: what headlines look like (geometric? condensed? serif? script accents?).
- **Shapes**: logo geometry, repeated graphic devices, corners (sharp vs rounded), lines, patterns.
- **Photo style**: warm/cool, people/objects, flash/natural, crowd/close-up.
- **Voice**: caption tone, slogans worth keeping as headlines (quote them exactly).
- **Place and culture**: city, materials, crafts, light, patterns that are local and meaningful (never stereotyped).

## B. Inspiration hunt

Aim for 20–40 references across: stands/booths, stages/LED content, tents/outdoor, hospitality/VIP, signage, print.
Search with the brand's mood and industry words: e.g. "luxury hospitality booth warm wood", "fintech stand neon
minimal", "telecom stage LED gradient", "Ramadan event decor modern", "pagoda tent branding festival".

### Behance (works via Apify; behance.net blocks plain curl)
1. Search page: Apify `apify--web-fetch` with `{"url":"https://www.behance.net/search/projects/<query>","formats":["links"],"wait":4000}`.
   Gallery links look like `https://www.behance.net/gallery/<id>/<slug>`.
2. Project page: same tool with `"formats":["html"],"wait":3000`. The result is large and gets saved to a file;
   pass that file to `ref_grab.py --behance-json <file>` (images come from `mir-s3-cdn-cf.behance.net`, which downloads directly).

### Pinterest (public boards work; search and single pins need a login)
Tested: `pinterest.com/search/...` shows a login wall, and a pin URL often redirects to the homepage. Public
**board** pages render with their pins.
1. Apify `apify--rag-web-browser` `/search` with `{"query":"pinterest <query> board","maxResults":3,"outputFormats":["markdown"]}`.
   Each result is a board (`pinterest.com/<user>/<board>/`) with its pin thumbnails (`i.pinimg.com/236x/...`).
   Save the result (big results are saved to a file automatically; else write the JSON to `work/pins_N.json`).
2. `ref_grab.py --pinterest-json <file> --per-board 8` upgrades thumbnails to 736x (served directly) and records the board.
3. The user's own boards: ask for the link and fetch it with `apify--web-fetch` (`"formats":["markdown"],"wait":5000`).
Boards are noisy: read the moodboard and drop off-topic images before choosing directions.

### Dribbble, award sites, real builds
Dribbble shots: web search `site:dribbble.com/shots <query>`, fetch the shot page, pass the image URL to `--images`.
Also search real built work ("<venue or city> expo stand", exhibition companies' portfolios) so the ideas stay buildable.

### Make it useful
- `moodboard.py work/refs work/moodboard.jpg --title "<brand> · references"` and read it.
- For each reference worth keeping, note *what* to learn: "tall lightbox tower as wayfinding", "ceiling ring banner",
  "LED content with one huge word", "rug + low lounge in brand colour". Learning targets, not looks to copy.
- Keep `sources.json`. Tell the user which sites worked and which blocked.
