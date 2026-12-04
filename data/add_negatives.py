#!/usr/bin/env python3
"""
Build a set of NEGATIVE (non-avocado) images and merge them into the training set.

Negatives teach the model "this is not an avocado" so it stops hallucinating.
We use COCO val2017 images (free, many people/objects) and add them to `train/`
as UNANNOTATED images (no boxes) -> the model learns to predict "no object".

RUN IN COLAB (Drive mounted). Edit the paths below.

Example:
    SRC_COCO_DIR   = wherever val2017 images + annotations were unzipped
    DATASET_DIR    = .../leveled_set   (the Roboflow COCO folder)
    N_NEGATIVES    = 400
"""
import json
import os
import random
import shutil
from pathlib import Path

# ---- EDIT THESE ----
DATASET_DIR = "/content/drive/MyDrive/avocado-ml-notebooks/train/leveled_set"     # source (clean)
OUTPUT_DIR = "/content/drive/MyDrive/avocado-ml-notebooks/train/leveled_set_withNeg"  # copy + negatives
COCO_VAL_DIR = "/content/coco/val2017"                 # images
COCO_ANN = "/content/coco/annotations/instances_val2017.json"
N_NEGATIVES = 400                                       # how many to add
EXCLUDE_ROUND_GREENISH = False   # set True to skip apple/orange/etc (keeps them as HARD negatives)
# --------------------

random.seed(42)

# COCO categories that look avocado-ish (round/oval/green-ish) — these are the HARD
# negatives that most confuse the model. If EXCLUDE_ROUND_GREENISH, skip them.
HARD_NAMES = {"apple", "orange", "broccoli", "banana", "sports ball", "donut"}


def copy_dataset(src: str, dst: str):
    """Copy the clean dataset to a new folder (unless it already exists)."""
    src_p, dst_p = Path(src), Path(dst)
    if dst_p.exists():
        print(f"Output already exists, reusing: {dst_p}")
        return
    print(f"Copying dataset {src_p} -> {dst_p} (this copies images, may take a bit)")
    shutil.copytree(src_p, dst_p)
    print("Copy done.")


def pick_negative_images(n):
    data = json.load(open(COCO_ANN))
    cats = {c["id"]: c["name"] for c in data["categories"]}
    # map image_id -> set of category names present
    img_cats = {}
    for a in data["annotations"]:
        img_cats.setdefault(a["image_id"], set()).add(cats.get(a["category_id"], ""))
    imgs = data["images"]
    random.shuffle(imgs)
    chosen = []
    for im in imgs:
        names = img_cats.get(im["id"], set())
        if not names:
            continue  # skip images with no objects
        if EXCLUDE_ROUND_GREENISH and (names & HARD_NAMES):
            continue
        fp = os.path.join(COCO_VAL_DIR, im["file_name"])
        if os.path.exists(fp):
            chosen.append(fp)
        if len(chosen) >= n:
            break
    return chosen


def merge_negatives(neg_paths):
    from PIL import Image

    train_dir = Path(OUTPUT_DIR) / "train"
    ann_path = train_dir / "_annotations.coco.json"
    data = json.load(open(ann_path))

    # Skip negatives we already added (idempotent: don't duplicate neg_* entries).
    existing = {i["file_name"] for i in data["images"] if str(i["file_name"]).startswith("neg_")}
    if existing:
        print(f"Output already has {len(existing)} negatives; skipping to avoid duplicates.")
        return

    max_img_id = max([i["id"] for i in data["images"]], default=0)
    added = 0
    for fp in neg_paths:
        max_img_id += 1
        fname = f"neg_{max_img_id:06d}.jpg"
        shutil.copy2(fp, train_dir / fname)
        w, h = Image.open(fp).size
        # Add image entry, NO annotation (so it is "no object").
        data["images"].append({
            "id": max_img_id,
            "file_name": fname,
            "width": w, "height": h,
        })
        added += 1

    json.dump(data, open(ann_path, "w"))
    print(f"Added {added} negative images to {train_dir} (valid/test untouched)")


def main():
    copy_dataset(DATASET_DIR, OUTPUT_DIR)
    negs = pick_negative_images(N_NEGATIVES)
    print(f"Found {len(negs)} candidate negatives")
    merge_negatives(negs)
    print(f"Done. Train with DATASET_DIR = {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
