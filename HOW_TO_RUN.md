# How to run the fine-tune (order + what to do if it stops)

## IMPORTANT — Colab save branch

When you save a notebook from Colab back to GitHub, it **force-pushes** and can wipe
recent commits on `main`. To avoid that:

- **Always save Colab changes to the `colab-workspace` branch**, NOT `main`.
- `main` = source of truth for scripts/notebooks (edited deliberately).
- In Colab: File → Save a copy in GitHub → choose branch `colab-workspace`.

If `main` ever gets clobbered, the local repo still has the work; re-merge and re-push.


## Files

| File | Purpose |
|------|---------|
| `data/download_coco_val.py` | Download COCO val2017 images+labels (for negatives) |
| `data/add_negatives.py` | Add non-avocado images to `train/` (unannotated) |
| `data/normalize_ripeness.py` | Labels 0–4 → 0–1 (the training notebook also does this inline) |
| `data/build_mini_slice.py` | Tiny dataset for a quick plumbing test |
| `training/fine_tune_ripeness_v2.ipynb` | The fine-tune (self-contained) |
| `eval/evaluate_scale.ipynb` | Check ripeness stage is correct |

Required: rf-detr fork branch `feature/regression-attribute-loss` (the notebook clones it).

---

## FAST PATH (recommended) — full train

1. Open `training/fine_tune_ripeness_v2.ipynb` in Colab (from GitHub).
2. Run **all cells in order**:
   - cell 0: mount Drive + clone scripts repo
   - cell 1: clone fork + install
   - cell 2: paths (defaults to FULL dataset)
   - cell 3: normalize labels
   - cell 4: train
3. When done, open `eval/evaluate_scale.ipynb`, point `CHECKPOINT_PATH` at
   `output_v2/checkpoint_best_regular.pth`, run it, read the "avg raw_level per stage" table.

## With negatives (nice-to-have, improves "not an avocado" rejection)

Run these in a Colab cell BEFORE training (cell 2 step):

```python
%cd /content/avocado-ml-notebooks
!python data/download_coco_val.py      # downloads COCO val2017 (~1GB)
!python data/add_negatives.py          # adds 400 non-avocado imgs to train/
```

Edit `add_negatives.py` paths if your COCO folder or dataset folder differs.

---

## MINI TEST (only for checking plumbing, NOT ripeness quality)

Ripeness quality CANNOT be judged from the mini set (too small; the head barely moves
from its 0.5 init). Use mini only to confirm code runs end-to-end.
- Set `MODE = "MINI"` in cell 2, EPOCHS=10.

---

## If Colab stops / times out

On resume, Re-run cell 0 → cell 1 → cell->2 cell 4. Cell 4 auto-resumes from `checkpoint_best_regular.pth`.
Do not re-run normalization repeatedly on a dataset you already normalized (harmless but
unnecessary — it's idempotent).

---

## What "good" looks like in eval

"avg raw_level per true stage": stage 1 ≈ 1, stage 3 ≈ 3, stage 5 ≈ 5.
If it's flat (~2.9 for all), the head hasn't learned — needs more epochs / the full
dataset / negatives.

---

## Loss curves — how to read training progress

**Loss = the model's error score. Lower is better.**
A loss curve is that error plotted over epochs.

- **Going DOWN** = learning. Keep going.
- **FLAT (stops dropping)** = stopped improving. Safe to stop.
- **Going UP** = getting worse (overfitting / LR too high). Stop; use the best checkpoint.

**Where to see it (automatically created after training):**
- `OUTPUT_DIR/metrics_plot.png` — the plot image (losses + validation mAP over epochs).
- `OUTPUT_DIR/results.json` — final metrics.
- (TensorBoard log also written to `OUTPUT_DIR` if you want interactive curves.)

## If training isn't done (curves still improving)

**Never start over — resume.**

1. Increase `EPOCHS` in the notebook (e.g. 40 → 90).
2. Re-run cell 0 → 1 → 2 → 4. Training resumes from `checkpoint.pth` (last epoch),
   so no work is lost.

Same applies if Colab times out mid-run: just re-run 0 → 1 → 2 → 4.

Free Colab can't run many epochs in one session (~12h cap). That's fine — training
resumes across sessions from `checkpoint.pth`.

## Checkpoint files — which is which

| File | Meaning | Use |
|------|---------|-----|
| `checkpoint.pth` | Last epoch saved (overwritten each epoch) | Crash-recovery **resume** |
| `checkpoint_best_regular.pth` | Best-mAP epoch | **Deploy / eval** this one |

