# Donut · ChatGPT Pets

![Donut resting his chin on the floor and staring straight up with big googly eyes](animations/idle.gif)

[**Donut.png**](Donut.png) is the complete ChatGPT Pets v2 sprite sheet honoring Donut—a gentle light-coffee Shiba Inu whose favorite habit was resting his head flat on the floor at his owner's feet while staring straight up with big earnest googly eyes, and whose favorite toy was his bright-orange carrot chew toy. Use this single file to create or restore Donut in ChatGPT Pets. The [animation reel](previews/Donut.gif), [pose map](previews/poses.png), [expressions banner](previews/Expressions.png) and [cursor preview](animations/look.gif) are for visual review only.

## ChatGPT Pets constraints

| Property | Required layout for new or replacement artwork |
| --- | --- |
| File | One static PNG or WebP with an alpha channel, at most 20 MiB (20,971,520 bytes) |
| Canvas | Exactly 1536 × 2288 px, 8 columns × 11 rows |
| Cell | Exactly 192 × 208 px, no gaps or outer margin between the grid and canvas |
| Frame order | Count rows and columns from 0 at the top left. Fill each row from left to right, starting at column 0. |
| Occupied cells | 57 animation frames plus 16 cursor directions, plus 1 resting pose at row 0, column 6 (`74` of `88` cells occupied). |
| Empty cells | Leave the other 14 cells fully transparent (`RGBA(0, 0, 0, 0)`). |

All sprites keep Donut, his low fox-brush tail, paws, and his carrot chew toy strictly inside each cell with clear 4 px minimum margins, clear canvas corners, color-decontaminated anti-aliased edges, and `RGBA(0, 0, 0, 0)` across all transparent pixels.

## Donut's markings & personality

- **Coat:** Light-coffee / café-au-lait brown (not yellow/orange) with snowy cream-white *urajiro* cheeks, muzzle, chest, and paws.
- **Forehead & ears:** Continuous M/heart-shaped white brow hairline rising seamlessly above his eyes with a central coffee-brown V widow's peak (no floating oval eyebrow dots), softly rounded plush Shiba ears with dark espresso-brown inner ears, and pale cream-buff tufts tucked right beneath the outer base of each ear.
- **Signature habit & favorite toy:** Always resting his head flat on the ground looking straight up at his owner with big googly eyes (`idle` and `waiting`), and lighting up with pure doggie joy whenever his plush orange carrot chew toy comes out (`jumping` and `running`).

## Animation rows

| Row | Pets state | Frames | Donut | Preview holds (ms) |
| ---: | --- | ---: | --- | --- |
| 0 | [`idle`](animations/idle.gif) | 6 (+ resting at col 6) | Rests his chin flat on the ground staring straight up with big googly eyes, blinking and twitching his ears | 280, 110, 110, 140, 140, 320 |
| 1 | [`running-right`](animations/running-right.gif) | 8 | Trots and bounds right with streaming fox-brush tail | 7 × 120, 220 |
| 2 | [`running-left`](animations/running-left.gif) | 8 | Trots and bounds left with streaming fox-brush tail | 7 × 120, 220 |
| 3 | [`waving`](animations/waving.gif) | 4 | Sits up and waves hello with his front white paw | 3 × 140, 280 |
| 4 | [`jumping`](animations/jumping.gif) | 5 | Leaps up joyfully (`30 px` vertical lift) to catch his carrot chew toy | 4 × 140, 280 |
| 5 | [`failed`](animations/failed.gif) | 8 | Sleepy wobble and dramatic sideways Shiba flop | 7 × 140, 240 |
| 6 | [`waiting`](animations/waiting.gif) | 6 | Rests low staring straight up with huge googly eyes and gives a polite expectant "boof!" | 5 × 150, 260 |
| 7 | [`running`](animations/running.gif) | 6 | Play-bows and happily chews/paws his orange carrot chew toy while work is in progress | 5 × 120, 220 |
| 8 | [`review`](animations/review.gif) | 6 | Scratches behind his ear with his hind paw and tilts his head curiously | 5 × 150, 280 |

The [idle → carrot leap → idle preview](previews/idle-jump-idle.gif) shows the transition from his signature ground-resting upward gaze into catching his carrot chew toy.

## Cursor directions

Rows 9 and 10 hold 16 individual clockwise `22.5°` head-turn poses starting at `0° up` (tilting his nose high with big upward googly eyes) while keeping his seated body, planted front paws, and right-side brush tail anchored in place (`0 px` baseline drift, `3.14 px` paw-centroid span).

| Row | Column 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| ---: | --- | --- | --- | --- | --- | --- | --- | --- |
| 9 | 0° up | 22.5° | 45° | 67.5° | 90° right | 112.5° | 135° | 157.5° |
| 10 | 180° down | 202.5° | 225° | 247.5° | 270° left | 292.5° | 315° | 337.5° |

## Automatic Setup with ChatGPT or Codex

If you send **`https://github.com/hr632/donut`** directly to **ChatGPT** (Work mode with the Pets connector) or **Codex**, the agent will read [**AGENTS.md**](AGENTS.md) and [**costumes/manifest.json**](costumes/manifest.json) to install Donut and configure automatic seasonal costume updates.

### Copy-paste prompt for ChatGPT / Codex
> Set up Donut from `https://github.com/hr632/donut` following `AGENTS.md`: install Donut as my active ChatGPT Pet, and set up the recurring scheduled task to check the repo for seasonal costumes and sprite updates.

### What the agent does automatically
1. **Installs Donut without duplicates:** Reads [`costumes/manifest.json`](costumes/manifest.json) to resolve today's active sheet (defaulting to [`Donut.png`](Donut.png), or an enabled seasonal costume matching today's `MM-DD` date), verifies the SHA-256, checks `list_pets`, runs `validate_pet_spritesheet` → `prepare_pet_upload` → `create_pet` (or `update_pet` if Donut already exists), and activates Donut via `select_pet`.
2. **Schedules seasonal costume & repo syncs:** Creates a recurring **Scheduled Task / Codex Automation** (weekly or daily) that revisits `https://github.com/hr632/donut`, checks [`costumes/manifest.json`](costumes/manifest.json) against Donut's currently installed sprite sheet (`get_pet_download_link` SHA-256), skips quietly when unchanged, and calls `update_pet` on Donut's durable `pet_id` whenever a seasonal costume window begins (e.g., Strawberry Bandana, Green Karakusa Swirl Bandana, or Winter Holiday) or an updated `Donut.png` is pushed to `main`.

## Manual create or update

1. Download [**Donut.png**](Donut.png) (`https://raw.githubusercontent.com/hr632/donut/main/Donut.png`) and inspect the motion previews in `animations/` and `previews/`.
2. Validate the exact file with `scripts/validate_atlas.py` or the ChatGPT Pets connector's `validate_pet_spritesheet` (`valid: true`, `errors: []`).
3. Use `prepare_pet_upload` to transfer the validated bytes, then call `create_pet` (or `update_pet` with Donut's existing `pet_id` to keep his identity across updates and costumes).
4. Confirm Donut is selected in ChatGPT.

This copy of `Donut.png` is `2,239,925` bytes. Its SHA-256 is `abdaceac49fcece5c9e47a65b58464e9706309dde31612afec68462c9e80ea27`.
