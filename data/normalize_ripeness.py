#!/usr/bin/env python3
"""
Normalize ripeness attribute to 0..1 in the training dataset.

Reads each split's `_annotations.coco.json`, rewrites every annotation's
`attributes.normalized_ripeness_id` to `(ripeness_id - 1) / 4`, and writes back.

Why: the fork's COCO parser sorts attribute-dict keys alphabetically and takes the
first value as the ripeness target. That value (`normalized_ripeness_id`) was 0..4;
the model + app expect 0..1. This script makes them consistent.

Run in Colab after mounting Drive, or locally. Point DATASET_DIR at the Roboflow
COCO folder containing train/valid/test.
"""
import json
import os
from pathlib import Path

DATASET_DIR = "/content/drive/MyDrive/Colab-Notebooks/train/leveled_set"  # adjust

SPLITS = ["train", "valid", "test"]


def normalize_annotations(json_path: Path) -> int:
    with open(json_path) as f:
        data = json.load(f)
    changed = 0
    for ann in data.get("annotations", []):
        attrs = ann.get("attributes")
        if not isinstance(attrs, dict):
            continue
        ripeness_id = attrs.get("ripeness_id")
        if ripeness_id is None:
            continue
        new_val = (float(ripeness_id) - 1.0) / 4.0
        if attrs.get("normalized_ripeness_id") != new_val:
            attrs["normalized_ripeness_id"] = new_val
            changed += 1
    with open(json_path, "w") as f:
        json.dump(data, f)
    return changed


def main():
    root = Path(DATASET_DIR)
    for split in SPLITS:
        jp = root / split / "_annotations.coco.json"
        if not jp.exists():
            print(f"SKIP (missing): {jp}")
            continue
        n = normalize_annotations(jp)
        print(f"{split}: normalized {n} annotations")


if __name__ == "__main__":
    main()
