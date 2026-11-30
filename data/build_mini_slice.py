#!/usr/bin/env python3
"""
Build a SMALL training slice (e.g. 300 images) for the mini-verification fine-tune.

Creates `leveled_set_mini` with train/valid/test subfolders and their
`_annotations.coco.json`, sampling evenly across ripeness stages so every stage 1..5
is represented. Run in Colab (Drive mounted) or locally; edit paths below.
"""
import json
import random
import shutil
from collections import defaultdict
from pathlib import Path

SRC = "/content/drive/MyDrive/avocaodo-ml-notebooks/train/leveled_set"   # full dataset
DST = "/content/drive/MyDrive/avocaodo-ml-notebooks/leveled_set_mini"  # output

SPLITS = ["train", "valid", "test"]
# How many images per stage (ripeness 1..5) to keep in the mini TRAIN set.
N_PER_STAGE = 60          # 60 * 5 = 300 train images

random.seed(42)


def slice_split(src_dir: Path, dst_dir: Path, split: str, n_per_stage: int):
    ann_path = src_dir / split / "_annotations.coco.json"
    if not ann_path.exists():
        return
    data = json.load(open(ann_path))
    images = data["images"]
    annotations = data["annotations"]

    # image_id -> stage
    id2stage = {}
    for a in annotations:
        attrs = a.get("attributes", {})
        if isinstance(attrs, dict):
            id2stage[a["image_id"]] = attrs.get("ripeness_id", 1)

    # group image ids by stage
    by_stage = defaultdict(list)
    for img in images:
        by_stage[id2stage.get(img["id"], 1)].append(img["id"])

    # sample evenly
    chosen = []
    for stage, ids in by_stage.items():
        chosen.extend(random.sample(ids, min(n_per_stage, len(ids))))
    chosen = set(chosen)

    keep_images = [i for i in images if i["id"] in chosen]
    keep_ids = {i["id"] for i in keep_images}
    keep_anns = [a for a in annotations if a["image_id"] in keep_ids]

    out_ann = {"info": data.get("info", {}), "licenses": data.get("licenses", []),
               "images": keep_images, "annotations": keep_anns,
               "categories": data.get("categories", [])}

    (dst_dir / split).mkdir(parents=True, exist_ok=True)
    for img in keep_images:
        shutil.copy2(src_dir / split / img["file_name"], dst_dir / split / img["file_name"])

    json.dump(out_ann, open(dst_dir / split / "_annotations.coco.json", "w"))
    print(f"{split}: kept {len(keep_images)} images")


def main():
    src = Path(SRC)
    dst = Path(DST)
    for split in SPLITS:
        slice_split(src, dst, split, N_PER_STAGE if split == "train" else 10)
    print("Done ->", DST)


if __name__ == "__main__":
    main()
