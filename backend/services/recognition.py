"""Food recognition.

1. If a custom-trained Keras model exists in ml_model/saved_model/, it is used (needs TensorFlow).
2. Otherwise a pretrained Food-101 Swin model (ONNX, int8, ~93 MB) is used via onnxruntime.
   It is downloaded from Hugging Face on first use and cached on disk.
"""
import io
import json
import os
import sys
import tempfile
import threading
import urllib.request

import numpy as np
from flask import current_app

MODEL_URL = os.getenv(
    "PRETRAINED_MODEL_URL",
    "https://huggingface.co/onnx-community/swin-finetuned-food101-ONNX/resolve/main/onnx/model_int8.onnx",
)
MODEL_PATH = os.getenv("PRETRAINED_MODEL_PATH", os.path.join(tempfile.gettempdir(), "food101_swin_int8.onnx"))
LABELS_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "pretrained", "food101_labels.json")
MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
STD = np.array([0.229, 0.224, 0.225], dtype=np.float32)

_lock = threading.Lock()
_session = {}


class ModelUnavailable(Exception):
    pass


def _model_dir():
    d = current_app.config["ML_MODEL_DIR"]
    if os.path.isabs(d):
        return d
    return os.path.abspath(os.path.join(os.path.dirname(__file__), "..", d))


def _predict_custom(image_bytes, top_k):
    d = _model_dir()
    if not os.path.exists(os.path.join(d, "saved_model", "food_model.keras")):
        raise ModelUnavailable("no custom model")
    if d not in sys.path:
        sys.path.insert(0, d)
    try:
        import predict as ml_predict
    except ImportError as exc:
        raise ModelUnavailable(f"TensorFlow/OpenCV not installed: {exc}")
    try:
        return ml_predict.predict_image(image_bytes, top_k=top_k)
    except ml_predict.ModelNotAvailable as exc:
        raise ModelUnavailable(str(exc))


def _load_pretrained():
    with _lock:
        if "s" in _session:
            return _session["s"], _session["labels"]
        try:
            import onnxruntime as ort
        except ImportError as exc:
            raise ModelUnavailable(f"onnxruntime not installed: {exc}")
        if not os.path.exists(MODEL_PATH) or os.path.getsize(MODEL_PATH) < 10_000_000:
            tmp = MODEL_PATH + ".part"
            try:
                urllib.request.urlretrieve(MODEL_URL, tmp)
                os.replace(tmp, MODEL_PATH)
            except Exception as exc:
                raise ModelUnavailable(f"could not download pretrained model: {exc}")
        opts = ort.SessionOptions()
        opts.intra_op_num_threads = 1
        sess = ort.InferenceSession(MODEL_PATH, opts, providers=["CPUExecutionProvider"])
        with open(LABELS_PATH, encoding="utf-8") as fh:
            labels = json.load(fh)
        _session["s"], _session["labels"] = sess, labels
        return sess, labels


def _preprocess(image_bytes):
    from PIL import Image, UnidentifiedImageError
    try:
        img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    except (UnidentifiedImageError, OSError):
        raise ValueError("Could not read the image file")
    img = img.resize((224, 224), Image.BICUBIC)
    arr = (np.asarray(img, dtype=np.float32) / 255.0 - MEAN) / STD
    return arr.transpose(2, 0, 1)[None, ...].astype(np.float32)


def _predict_pretrained(image_bytes, top_k):
    sess, labels = _load_pretrained()
    x = _preprocess(image_bytes)
    logits = sess.run(None, {sess.get_inputs()[0].name: x})[0][0]
    e = np.exp(logits - logits.max())
    probs = e / e.sum()
    idx = np.argsort(probs)[::-1][:top_k]
    return [{"label": labels[i], "confidence": round(float(probs[i]), 4)} for i in idx]


def predict_image(image_bytes, top_k=3):
    try:
        return _predict_custom(image_bytes, top_k)
    except ModelUnavailable:
        return _predict_pretrained(image_bytes, top_k)
