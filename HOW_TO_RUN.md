# How to run the fine-tune (order + what to do if it stops)

This is the run order for fixing the ripeness scale with the v2 training.

## Quick reference — what each piece does

| File | Purpose |
|------|---------|
| `data/build_mini_slice.py` | Build a tiny dataset (~300 imgs) for a cheap test run |
| `data/normalize_ripeness.py` | Change ripeness labels from 0–4 to 0–1 (fixes scale) |
| `training/fine_tune_ripeness_v2.ipynb` | The fine-tune (regression loss, best-only checkpoints) |
| `eval/evaluate_scale.ipynb` | Check if ripeness stage is now correct |

Also required: the rf-detr fork on branch
`feature/regression-attribute-loss` (it has the regression-loss patch).

---

## PART 1 — MINI TEST (do this FIRST, cheap, ~30–60 min free)

This proves the fix works before you spend time on the full run.

1. **Run `data/build_mini_slice.py`** (in Colab) — creates `leveled_set_mini`.
2. **Open + run `training/fine_tune_ripeness_v2.ipynb`**, but change ONE thing:
   - set `dataset_dir` to `.../leveled_set_mini` (not `leveled_set`)
   - set `epochs` to about `10`
3. **Open + run `eval/evaluate_scale.ipynb`**, set:
   - `CHECKPOINT_PATH` = the saved `checkpoint_best_regular.pth`
   - `DATASET_DIR` = `.../leveled_set_mini`
4. **Look at the bottom table** ("avg raw_level per true stage"):
   - Stage 1 should be ~1.0, stage 3 ~3.0, stage 5 ~5.0.
   - If YES → the fix is correct → go to PART 2.
   - If NO → stop and report back (don't do the full run).

---

## PART 2 — FULL TRAIN (only after the mini test passes)

1. **Run `data/normalize_ripeness.py`** on the FULL dataset (`leveled_set`).
   - This is idempotent (safe to run more than once).
2. **Add negatives** (non-avocado images) to `train/` if you have them ready
   (OPTIONAL for this scale-fix run; required for the hallucination fix later).
3. **Run `training/fine_tune_ripeness_v2.ipynb`** with:
   - `dataset_dir` = full `leveled_set`
   - `epochs` = 40 (or more)
4. **Run `eval/evaluate_scale.ipynb`** against the full dataset.
5. If stages track correctly → extract the best checkpoint → deploy (separate step).

---

## WHAT TO DO IF COLAB STOPS / TIMES OUT

You do NOT lose work. Just re-run, in order:

1. Re-run the **setup cell** (mount Drive + clone fork).  ← "## 1" cell in training nb
2. Re-run the **train cell** (## 3). It auto-resumes from
   `checkpoint_best_regular.pth` — no need to re-normalize or rebuild data.

The training notebook already handles this: the `resume` variable points at
`checkpoint_best_regular.pth`, so a re-run continues from the best saved weights.

- Saved each epoch → `checkpoint.pth` (latest)
- Saved when model improves → `checkpoint_best_regular.pth` (best)

If you need to start completely over, delete `checkpoint_best_regular.pth` from Drive
and restore the original `_annotations.coco.json` before re-running.

---

## Golden rules

- Always run the MINI TEST before the FULL train.
- Every notebook/script is on GitHub FIRST — don't edit a copy on Drive and lose track.
- Report the "avg raw_level per true stage" table after each eval; that's the signal.
