"""Load the trained model once and classify images. Used by the Flask backend."""
import json
import os
import numpy as np
from preprocess import preprocess_batch

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(HERE, "saved_model", "food_model.keras")
LABELS_PATH = os.path.join(HERE, "saved_model", "class_names.json")
_cache = {}


class ModelNotAvailable(Exception):
    pass


def _load():
    if "model" not in _cache:
        if not (os.path.exists(MODEL_PATH) and os.path.exists(LABELS_PATH)):
            raise ModelNotAvailable("No trained model found in ml_model/saved_model/")
        import tensorflow as tf  # imported lazily so the API starts even without TF
        _cache["model"] = tf.keras.models.load_model(MODEL_PATH)
        with open(LABELS_PATH, encoding="utf-8") as fh:
            _cache["labels"] = json.load(fh)
    return _cache["model"], _cache["labels"]


def predict_image(image_bytes: bytes, top_k: int = 3):
    model, labels = _load()
    probs = model.predict(preprocess_batch(image_bytes), verbose=0)[0]
    idx = np.argsort(probs)[::-1][:top_k]
    return [{"label": labels[i], "confidence": round(float(probs[i]), 4)} for i in idx]


if __name__ == "__main__":
    import sys
    with open(sys.argv[1], "rb") as fh:
        for p in predict_image(fh.read()):
            print(p)
