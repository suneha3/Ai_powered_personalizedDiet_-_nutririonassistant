"""Merge downloaded datasets into ml_model/dataset/<class_name>/*.jpg

Usage (from ml_model/):
  python training/prepare_dataset.py --food101 "C:/data/food-101/images" --indian "C:/data/indian-food/Indian Food Images" --per-class 300

* Food-101 images live in  <root>/images/<class>/*.jpg   (101 classes)
* The Kaggle Indian Food Images dataset lives in <root>/<class>/*.jpg (80 classes)
--classes lets you keep only some classes (smaller, faster, more accurate on a laptop).
"""
import argparse
import os
import random
import shutil

OUT = os.path.join(os.path.dirname(__file__), "..", "dataset")
EXT = (".jpg", ".jpeg", ".png")


def copy_source(src, per_class, keep, seed=42):
    if not src:
        return 0
    random.seed(seed)
    total = 0
    for cls in sorted(os.listdir(src)):
        folder = os.path.join(src, cls)
        if not os.path.isdir(folder):
            continue
        name = cls.lower().replace(" ", "_").replace("-", "_")
        if keep and name not in keep:
            continue
        files = [f for f in os.listdir(folder) if f.lower().endswith(EXT)]
        random.shuffle(files)
        dest = os.path.join(OUT, name)
        os.makedirs(dest, exist_ok=True)
        for f in files[:per_class]:
            shutil.copy(os.path.join(folder, f), os.path.join(dest, f"{name}_{f}"))
            total += 1
    return total


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--food101")
    ap.add_argument("--indian")
    ap.add_argument("--per-class", type=int, default=300)
    ap.add_argument("--classes", help="comma separated class names to keep (default: all)")
    a = ap.parse_args()
    keep = {c.strip() for c in a.classes.split(",")} if a.classes else None
    n = copy_source(a.food101, a.per_class, keep) + copy_source(a.indian, a.per_class, keep)
    print(f"Copied {n} images into {os.path.abspath(OUT)}")
