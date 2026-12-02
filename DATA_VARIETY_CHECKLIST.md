# Data Variety Checklist — making the model work in the real world

Purpose: this run proves the pipeline + ripeness fix on clean data. Real users (supermarket
demos, phone photos) are messy. This note lists what to collect next so the model
generalizes AND can catch subtle ripeness differences.

## Why this matters
Clean, centered, studio-like photos can give great validation numbers but fail on real
photos (hands, clutter, bad light, angles). Ripeness especially needs varied lighting so
skin/color cues aren't washed out.

## What to add (priority order)

### 1. Real-world capture conditions (biggest win)
- Phone photos, same camera users will actually use.
- Hand-held avocado (hand visible), sitting on a table, in a basket.
- Varied backgrounds: kitchen counter, store shelf, cloth, clutter.
- Varied lighting: indoor warm, cool LED, window daylight, shadows, low light, flash/glare.
- Varied angles and distances; slightly off-center, partially cropped.

### 2. Subtle-difference coverage (for ripeness accuracy)
- Deliberately capture the SAME avocado across several consecutive days as it ripens.
- Keep the adjacent stages (e.g. 2 vs 3, 3 vs 4) well represented — these are where
  errors happen.
- Include edge cases: exactly-bordering avocados, overripe/bruised, damaged skin.
- Keep lighting consistent WITHIN a ripening series so the only change is ripeness.

### 3. Negatives that look real
- Non-avocado objects in real settings: green apple, lime, kiwi, egg, potato, hand, face,
  empty shelf, random clutter.
- Especially ROUND/GREEN objects — the main confusers.
- Mix in clean-object negatives AND messy-scene negatives.

### 4. Hard negatives (the ones that break models)
- Avocado-like but not avocado (the above).
- Partially visible avocados, cut-open avocado halves.
- Reflective/glare conditions.

## Annotation detail to improve (richer labels)
Current labels: bbox + `attributes {ripeness_id, normalized_ripeness_id}`.
To capture subtle differences, consider adding per-annotation:
- `damage` (e.g. "none" | "bruise" | "cut" | "brown") — admin-flagged.
- `notes` — free-text on what distinguishes this stage visually.
- `lighting` (optional) — helps debugging stage confusion caused by light.
- Keep `ripeness_id` (1–5) as the ground truth stage.

(These map to the admin-labeling work already planned; adds signal for both ripeness
and damaged-avocado detection.)

## Target mix (rough guide)
- Keep positives and negatives balanced-ish; negatives ~25–50% of positive count.
- Ensure every stage (1..5) has real-world examples, not just clean ones.
- Don't let one background/lighting dominate.

## How to know it worked
- After retraining, evaluate on a HELD-OUT set of REAL-WORLD photos (not your clean set).
- Watch: ripeness stage table accuracy + false "avocado" rate on non-avocados.
- If clean-data metrics are great but real-world metrics are poor → the gap is data
  variety, add more of section 1.

## Reminder
Always commit dataset-prep / annotation scripts to `avocado-ml-notebooks` before running.
Negatives go in `train/` only; keep `valid/` and `test/` clean for honest measurement.
