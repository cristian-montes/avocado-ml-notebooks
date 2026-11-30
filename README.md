# Avocado ML Notebooks

All Colab notebooks for data prep, cleaning, extraction, training/fine-tuning, and
evaluation of the avocado ripeness model.

## Rule (from the build project)
Any script/notebook run in Colab MUST be committed to GitHub here FIRST, so every
change is tracked.

## Layout
| Folder | Purpose |
|--------|---------|
| `training/` | Fine-tuning / training notebooks |
| `data/` | Data prep, cleaning, extraction, labeling |
| `eval/` | Evaluation / metrics notebooks |

## Branches
- `main` = production/working notebooks only
- `develop` = integration (feature → develop via PR)

Never run an untracked notebook directly in Drive; clone/pull this repo into Drive first.
