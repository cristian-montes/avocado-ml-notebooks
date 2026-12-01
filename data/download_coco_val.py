#!/usr/bin/env python3
"""
Download COCO val2017 images + annotations (for negatives). Run in Colab first.

Creates:
    /content/coco/val2017/                         (5,000 images)
    /content/coco/annotations/instances_val2017.json
"""
import os
import subprocess

BASE = "/content/coco"
IMG_ZIP = f"{BASE}/val2017.zip"
ANN_ZIP = f"{BASE}/annotations_trainval2017.zip"


def sh(cmd):
    print("$", cmd)
    subprocess.run(cmd, shell=True, check=True)


def main():
    os.makedirs(BASE, exist_ok=True)
    if not os.path.exists(f"{BASE}/val2017"):
        sh(f"wget -q http://images.cocodataset.org/zips/val2017.zip -O {IMG_ZIP}")
        sh(f"unzip -q {IMG_ZIP} -d {BASE}")
    if not os.path.exists(f"{BASE}/annotations/instances_val2017.json"):
        sh(f"wget -q http://images.cocodataset.org/annotations/annotations_trainval2017.zip -O {ANN_ZIP}")
        sh(f"unzip -q {ANN_ZIP} -d {BASE}")
    print("COCO val2017 ready at", BASE)


if __name__ == "__main__":
    main()
