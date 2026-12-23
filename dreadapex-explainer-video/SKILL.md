---
name: dreadapex-explainer-video
description: >-
  Turn a voice-over recording plus its exact spoken script into a finished 1920x1080, 30 fps
  animated explainer video with cel-shaded black-outlined objects, realistic articulated characters,
  varied atmospheric scenes, minimal non-slide text, and pause-synced transitions. Use whenever the
  user provides a voice-over or narration audio file with its script and asks for an animated
  explainer video, visual short, or DreadApex-style video. Fully procedural (Python + Pillow + NumPy + FFmpeg).
---

# DreadApex Explainer Video

Input: **voice-over audio** + **exact spoken text**. Output: `out.mp4` (H.264 + untouched voice-over, length = audio + 0.3 s fade-out tail).

This skill renders **visual-first 2D animation**: realistic articulated characters, cel-shaded multi-part objects with **bold black ink outlines (`#0B0E14`)**, varied atmospheric backgrounds, and **minimal text** (never slide decks). See [style-guide.md](./references/style-guide.md) and [beats-schema.md](./references/beats-schema.md).

## Workflow

1. **Collect inputs.** Obtain the audio file and exact spoken text (save to `script.txt`, one sentence per line). Never guess missing words.
2. **Align**: `python scripts/align.py voice.mp3 script.txt -o alignment.json`
   Inspect sentence timings. If `confidence=low`, retry with `--noise -30` or `--min-pause 0.15`.
3. **Plan visual-first beats**: write `beats.json` per [beats-schema.md](./references/beats-schema.md).
   - Default to `STORY`, `PROCESS`, and graphic-rich scenes where **characters and outlined objects occupy 75–85% of the frame**.
   - Rotate backgrounds (`studio`, `daylight`, `paper`, `city`, `lab`, `sunset`, `deep`, `midnight`) to fit the narration instead of repeating dark radar screens.
4. **Validate**: `python scripts/plan.py beats.json voice.mp3 --alignment alignment.json`
   Checks cue words, pause-aligned cuts, spoken numbers, slide-like text-only beats, and enforces low text density (`<= 4` words per label, `<= 10` total words per beat).
5. **Preview & inspect**: `python scripts/render.py beats.json voice.mp3 x.mp4 --alignment alignment.json --preview sheet.jpg`
   Also pass `--stills 2.5,6.0` for full-res inspection. View the generated images to verify framing, character poses, black outlines, and zero overlapping labels.
6. **Final render**:
   `python scripts/render.py beats.json voice.mp3 out.mp4 --alignment alignment.json --ss 2 --crf 18`
   (Run in background if long; `--ss 1.5` is the default fast/clean balance, `--ss 1` for quick drafts.)

Requirements: Python 3 with `numpy` + `Pillow`, `ffmpeg`/`ffprobe`. Poppins fonts are bundled in `assets/fonts`.

## Choosing Scenes (Visual-First Mapping)

| Narrator does… | Scene | Visual approach |
|---|---|---|
| tells a story, action, or concept | `STORY` | Full environment + realistic articulated characters (`talk`, `walk`, `point`, `think`, `work`, `celebrate`) + black-outlined objects & connectors; optional short caption |
| explains a mechanism or steps | `PROCESS` | 2–4 animated outlined objects/characters linked by flowing arrows; 1–2 word labels max |
| introduces a big subject | `KEYWORD` | Large hero object or character + compact headline (never a bare text slide) |
| contrasts two ideas or groups | `SPLIT` | Side-by-side animated objects/characters + divider/barrier + highlighted target |
| singles out one from a crowd | `SWARM` | Outlined crowd + standout cel-shaded hero + expanding pulse ring |
| breaks down parts of a subject | `ANATOMY` | Large outlined subject or character + collision-free callout pills + shaded zoom/detail inset |
| compares sizes or distances | `SCALE` | Clean-step ruler + outlined blocks/vehicles + optional character for human scale |
| highlights a key statistic | `STAT` | Animated count-up paired with visual proof (object/character), not naked numbers |
| lists 2–8 distinct items | `GRID` | Outlined animated object cards revealed in reading order with 1–2 word labels |

For topics needing a custom diagram or specialized object not in `scripts/dx_objects.py`, add a scene in `scripts/dx_scenes.py` or an outlined object helper in `scripts/dx_objects.py`, or define custom polygons in `beats.json -> shapes` (all polygons automatically get cel-shading + black ink outlines).

## Non-Negotiable Rules

- **Minimal text, zero slides**: Every label `<= 4` words (prefer 1–2); avoid stacking title + kicker + pill + headline on one beat. Screen shows the action; narrator tells the story.
- **Black-outlined animated look**: Characters and objects always render with cel-shading and crisp `#0B0E14` ink outlines on contrasting atmospheric backgrounds.
- **Realistic characters**: Prefer `dx_characters.draw_character` (6.8-head proportions, 3/4 face, blinking eyes, outfits, animated poses) over static blobs.
- **Pause-locked cuts**: Scene transitions occur only in `>= 0.2 s` speech silences via 0.2–0.4 s cross-fades; elements enter `0.15 s` before their cue word.
- **Spoken numbers only**: Counters land on the exact spoken digit; hold `>= 0.8 s`.
- **Clean branding**: Default `settings.watermark` is `""` (empty unless requested).
