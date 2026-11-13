"""Train a MobileNetV2 transfer-learning food classifier.

Run from ml_model/:   python training/train.py --epochs 10 --fine-tune-epochs 10
Outputs: saved_model/food_model.keras, class_names.json, training_history.json
"""
import argparse
import json
import os
import sys
import tensorflow as tf
from tensorflow.keras import layers, models

sys.path.insert(0, os.path.dirname(__file__))
from data import load, SAVED_DIR, IMG_SIZE


def build_model(num_classes):
    augment = tf.keras.Sequential([layers.RandomFlip("horizontal"), layers.RandomRotation(0.08),
                                   layers.RandomZoom(0.15), layers.RandomContrast(0.15)])
    base = tf.keras.applications.MobileNetV2(input_shape=(IMG_SIZE, IMG_SIZE, 3), include_top=False, weights="imagenet")
    base.trainable = False  # phase 1: only train the new classification head
    inputs = layers.Input((IMG_SIZE, IMG_SIZE, 3))
    x = augment(inputs)  # augmentation is automatically inactive at inference time
    x = layers.Rescaling(1 / 127.5, offset=-1)(x)  # MobileNetV2 expects [-1, 1]
    x = base(x, training=False)
    x = layers.GlobalAveragePooling2D()(x)
    x = layers.Dropout(0.3)(x)
    outputs = layers.Dense(num_classes, activation="softmax")(x)
    return models.Model(inputs, outputs), base


def main(epochs, ft_epochs):
    train_ds, val_ds = load("training", True), load("validation", False)
    class_names = train_ds.class_names
    print(f"{len(class_names)} classes found")
    autotune = tf.data.AUTOTUNE
    train_ds, val_ds = train_ds.prefetch(autotune), val_ds.prefetch(autotune)
    model, base = build_model(len(class_names))
    cb = [tf.keras.callbacks.EarlyStopping(patience=3, restore_best_weights=True, monitor="val_accuracy"),
          tf.keras.callbacks.ReduceLROnPlateau(patience=2, factor=0.3)]

    model.compile(optimizer=tf.keras.optimizers.Adam(1e-3), loss="categorical_crossentropy", metrics=["accuracy"])
    h1 = model.fit(train_ds, validation_data=val_ds, epochs=epochs, callbacks=cb)
    hist = {k: [float(v) for v in vals] for k, vals in h1.history.items()}

    if ft_epochs > 0:  # phase 2: unfreeze the top of MobileNetV2 and train gently
        base.trainable = True
        for layer in base.layers[:-30]:
            layer.trainable = False
        model.compile(optimizer=tf.keras.optimizers.Adam(1e-5), loss="categorical_crossentropy", metrics=["accuracy"])
        h2 = model.fit(train_ds, validation_data=val_ds, epochs=ft_epochs, callbacks=cb)
        for k, vals in h2.history.items():
            hist.setdefault(k, []).extend(float(v) for v in vals)

    os.makedirs(SAVED_DIR, exist_ok=True)
    model.save(os.path.join(SAVED_DIR, "food_model.keras"))
    with open(os.path.join(SAVED_DIR, "class_names.json"), "w", encoding="utf-8") as fh:
        json.dump(class_names, fh, indent=2)
    with open(os.path.join(SAVED_DIR, "training_history.json"), "w") as fh:
        json.dump(hist, fh, indent=2)
    print("Saved model to", SAVED_DIR, "- now run: python training/evaluate.py")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--epochs", type=int, default=10)
    ap.add_argument("--fine-tune-epochs", type=int, default=10)
    a = ap.parse_args()
    main(a.epochs, a.fine_tune_epochs)
