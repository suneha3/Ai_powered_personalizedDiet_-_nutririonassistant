"""Dataset loading shared by train.py and evaluate.py (same seed => same split)."""
import os
import tensorflow as tf

ROOT = os.path.join(os.path.dirname(__file__), "..")
DATASET_DIR = os.path.abspath(os.path.join(ROOT, "dataset"))
SAVED_DIR = os.path.abspath(os.path.join(ROOT, "saved_model"))
IMG_SIZE, BATCH, SEED, VAL_SPLIT = 224, 32, 123, 0.2


def load(subset, shuffle):
    if not os.path.isdir(DATASET_DIR) or not os.listdir(DATASET_DIR):
        raise SystemExit("ml_model/dataset is empty. Follow the dataset steps in README.md first.")
    return tf.keras.utils.image_dataset_from_directory(
        DATASET_DIR, validation_split=VAL_SPLIT, subset=subset, seed=SEED, shuffle=shuffle,
        image_size=(IMG_SIZE, IMG_SIZE), batch_size=BATCH, label_mode="categorical")
