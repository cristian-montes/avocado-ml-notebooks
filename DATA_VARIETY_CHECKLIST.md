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

### 5. MULTIPLE avocados in one image (important — currently missing)
Current dataset = exactly ONE avocado per image. Real scenes (supermarket bins, piles,
shared trays) have MANY. Add:
- Several avocados in one frame (2, 3, 5, 10+ avocados).
- Mixed stages in one image (some ripe, some not) — forces the model to box each one.
- Supermarket bin / display cases / piles.
- Overlapping/touching avocados.
- Some at different depths (foreground sharp, background blurred).

Annotation note: label EACH avocado with its own box + stage (per-avocado `ripeness_id`).
This is the only case where multiple annotations per image are expected.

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

---

## Collection plan in PHASES

Do this in batches; measure after each batch, then fill gaps. Do not try to collect it all
at once. Each phase lists exactly what kind of photos to take.

### PHASE 1 — First real-world batch (~500–800 positives + ~200 negatives)
Goal: get a big jump from the clean-data model. 100–150 positives per stage.

**Positives — per stage (1..5):**
- Angles: top-down (~40%), side (~30%), 45° angle (~30%).
- Lighting: window daylight, indoor warm LED, cool LED, low light, shadowed (spread evenly).
- Backgrounds: kitchen counter, table, hand-held, cloth/towel, store shelf.
- Distance: near (fills frame) and far (smaller in frame).

**Negatives (~200):**
- Round/green offenders: lime, green apple, kiwi, egg, potato (~60%).
- Real scenes: empty plate/shelf, cluttered counter, hand alone, face (~40%).

### PHASE 2 — Fix the gaps (amount depends on Phase 1 eval)
Goal: target whatever the eval table gets wrong.

- If **adjacent stages confuse** (2 vs 3, 3 vs 4): add more of exactly those, across the
  SAME lighting/backgrounds.
- If **low-light mistakes**: add more dim/shadow shots per stage.
- If **false "avocado" on negatives**: add more hard negatives (round/green + messy scenes).
- Add another ~30–50% of Phase 1 volume, focused on the weak spots.

### PHASE 3 — Subtle-difference series (the "wow")
Goal: master the close boundaries.

- 50–100 individual avocados, photographed **daily for 5–7 days each**.
- Keep the **same lighting + background + angle within each avocado's series** so the
  only change is ripeness.
- Result: ~250–700 images that teach the 2↔3 and 3↔4 transitions precisely.

### PHASE 4 — Ongoing (flywheel)
- Every demo/user photo (with known stage) gets added back into training over time.

### Totals to aim for
- ~1,500–2,500 real positives (300–500/stage, varied) + 500–1,000 negatives.
- Plus the daily series from Phase 3 for subtle accuracy.
- No single background/lighting should exceed ~20% of a stage's images.

## How to know it worked
- After retraining, evaluate on a HELD-OUT set of REAL-WORLD photos (not your clean set).
- Watch: ripeness stage table accuracy + false "avocado" rate on non-avocados.
- If clean-data metrics are great but real-world metrics are poor → the gap is data
  variety, add more of section 1.

## Reminder
Always commit dataset-prep / annotation scripts to `avocado-ml-notebooks` before running.
Negatives go in `train/` only; keep `valid/` and `test/` clean for honest measurement.
