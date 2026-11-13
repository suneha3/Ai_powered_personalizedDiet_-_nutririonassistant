"""Bridge between Flask and the TensorFlow model in ml_model/."""
import os
import sys
from flask import current_app


class ModelUnavailable(Exception):
    pass


def _model_dir():
    d = current_app.config["ML_MODEL_DIR"]
    if os.path.isabs(d):
        return d
    return os.path.abspath(os.path.join(os.path.dirname(__file__), "..", d))


def predict_image(image_bytes, top_k=3):
    d = _model_dir()
    if d not in sys.path:
        sys.path.insert(0, d)
    try:
        import predict as ml_predict  # ml_model/predict.py
    except ImportError as exc:
        raise ModelUnavailable(f"TensorFlow/OpenCV not installed in the backend environment: {exc}")
    try:
        return ml_predict.predict_image(image_bytes, top_k=top_k)
    except ml_predict.ModelNotAvailable as exc:
        raise ModelUnavailable(str(exc))
