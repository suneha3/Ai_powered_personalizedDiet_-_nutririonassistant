"""Image preprocessing shared by training-time checks and the prediction API.

We resize with OpenCV and return RAW pixel values (0-255, RGB, float32).
The model itself contains a Rescaling layer (x / 127.5 - 1) that converts to the
range MobileNetV2 expects, so training and prediction cannot get out of sync.
"""
import cv2
import numpy as np

IMG_SIZE = 224  # MobileNetV2 default input size


def preprocess_bytes(image_bytes: bytes) -> np.ndarray:
    arr = np.frombuffer(image_bytes, dtype=np.uint8)
    img = cv2.imdecode(arr, cv2.IMREAD_COLOR)  # BGR
    if img is None:
        raise ValueError("Could not read the image. Upload a valid JPG/PNG/WEBP file.")
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    img = cv2.resize(img, (IMG_SIZE, IMG_SIZE), interpolation=cv2.INTER_AREA)
    return img.astype("float32")  # shape (224, 224, 3)


def preprocess_batch(image_bytes: bytes) -> np.ndarray:
    return np.expand_dims(preprocess_bytes(image_bytes), axis=0)
