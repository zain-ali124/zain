# DreadApex Visual-First Style Guide (1920x1080, 30 fps)

## Core Philosophy: Animation First, Text Minimal
Videos must look like **hand-animated visual storytelling**, never PowerPoint slides or text-heavy explainer decks.
- **75–85% of every frame is illustrated action**: realistic articulated characters, multi-part cel-shaded objects, environments, and motion.
- **Bold Black Ink Outlines (`#0B0E14`)**: Every character, limb, prop, and object is drawn with directional cel-shading and a crisp black outline so it reads unmistakably as an animated illustration.
- **Sparse Text**: Screen illustrates while the narrator explains. Never put subtitles or full phrases on screen. Prefer **0–2 short visual anchors** (1–3 words each, max 4 words, max ~10 words total in a beat).

## Pipeline
`voice + script` → `align.py` (sentence & word timings) → `beats.json` (visual-first scenes) → `plan.py` (cues, low-text check, spoken numbers, pause cuts) → `render.py` (`frame(t)` → cross-fade inside pauses → subtle vignette + film grain → fade to black → H.264 + untouched voice-over).

## Modern Color System & Environments
High-contrast editorial palette engineered so **black ink outlines (`#0B0E14`) pop cleanly**:
- **Primary neutrals**: `cream` (`#FAF7F0`), `muted` (`#94A3B8`), `slate` (`#334155`), `navy` (`#0F172A`), `ink` (`#0B0E14`).
- **Accents (max 3 per scene)**: `cyan` (`#38BDF8`), `teal` (`#14B8A6`), `coral` (`#FF5E5B`), `amber` (`#F59E0B`), `mint` (`#10B981`), `indigo` (`#6366F1`).
- **Varied atmospheric backgrounds (`bg`)** — match the mood instead of repeating dark radar screens:
  - `studio` *(default)*: luminous slate-indigo stage with soft center spotlight & ground plane (`0.775 * H`).
  - `daylight` / `sky`: bright sky with drifting cel clouds, distant hills, green ground plane (auto-switches text to dark ink!).
  - `paper` / `light`: warm off-white editorial paper stage (auto-switches text to dark ink!).
  - `city`: twilight skyline with warm lit windows & street ground plane.
  - `lab` / `office`: architectural interior with light shafts & floor plane.
  - `sunset`: warm golden-hour ridge horizon.
  - `deep`: luminous ocean teal with caustic god-rays.
  - `midnight`: starry night horizon.
  - `river`: calm misty shoreline & animated waterline.
  - `data`: sleek radial-lit tech grid with faint radar sweep.

## Realistic Articulated Characters (`dx_characters.py`)
Characters are 6.8-head proportioned with 3/4 face geometry, sclera/iris/pupil/catchlight eyes, automatic natural blinking, expressive eyebrows, animated talking mouths, layered hair, cel-shaded outfits, contact shadows, and bold black outlines:
- **Roles**: `casual`, `business`/`suit`, `scientist`, `doctor`, `tech`, `explorer`, `creator`.
- **Poses**: `idle`, `talk`, `walk`, `run`, `point`, `present`, `think`, `celebrate`, `work`, `worry`.
- **Expressions**: `neutral`, `happy`, `focused`, `serious`, `surprised`, `worried`, `curious`.
- **Customization**: `skin` (`light`, `fair`, `warm`, `tan`, `olive`, `brown`, `deep`), `hair_style` (`short`, `quiff`, `parted`, `bob`, `long`, `ponytail`, `curly`, `bald`), `hair_color`, `top_color`, `pants_color`, `accent_color`, `glasses`, `beard`, `facing` (`right`/`left`), `move_to` (smooth walk/travel across frame!).

## Typography & Motion Rules
- **Fonts**: Poppins Bold (headlines/counters) + SemiBold/Medium (tags), tabular digits for counters.
- **No watermark by default**: Set `settings.watermark` only if branding is explicitly requested.
- **Sync rules**:
  1. Cut scenes only inside speech pauses (`>= 0.2 s`); cross-fade 0.2–0.4 s centered in the pause.
  2. Elements enter 0.15 s before their cue word (`*_cue`).
  3. Count-ups land cleanly on the spoken number; hold `>= 0.8 s`.
  4. Camera drift (1.2% zoom + subtle pan) and ambient motion run continuously.
  5. Soft `-20%` vignette + light grain (`sigma 1.2`) + `0.7 s` tail fade to black.
