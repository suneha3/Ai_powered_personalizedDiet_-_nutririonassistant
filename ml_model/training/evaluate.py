"""Evaluate the saved model on the held-out validation split.

Run from ml_model/:  python training/evaluate.py
Writes saved_model/metrics.json, classification_report.csv, confusion_matrix.csv
These files are the ONLY valid source for accuracy numbers you quote in your report.
"""
import json
import os
import sys
import numpy as np
import pandas as pd
import tensorflow as tf
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

sys.path.insert(0, os.path.dirname(__file__))
from data import load, SAVED_DIR


def main():
    model = tf.keras.models.load_model(os.path.join(SAVED_DIR, "food_model.keras"))
    with open(os.path.join(SAVED_DIR, "class_names.json"), encoding="utf-8") as fh:
        names = json.load(fh)
    val = load("validation", False)  # shuffle=False keeps labels aligned with predictions
    y_true = np.concatenate([np.argmax(y.numpy(), axis=1) for _, y in val])
    probs = model.predict(val, verbose=1)
    y_pred = np.argmax(probs, axis=1)
    top3 = np.mean([t in np.argsort(p)[-3:] for t, p in zip(y_true, probs)])

    report = classification_report(y_true, y_pred, labels=range(len(names)), target_names=names,
                                   output_dict=True, zero_division=0)
    pd.DataFrame(report).T.to_csv(os.path.join(SAVED_DIR, "classification_report.csv"))
    pd.DataFrame(confusion_matrix(y_true, y_pred, labels=range(len(names))), index=names, columns=names) \
        .to_csv(os.path.join(SAVED_DIR, "confusion_matrix.csv"))
    metrics = {"validation_images": int(len(y_true)), "accuracy": float(accuracy_score(y_true, y_pred)),
               "top3_accuracy": float(top3), "macro_precision": report["macro avg"]["precision"],
               "macro_recall": report["macro avg"]["recall"], "macro_f1": report["macro avg"]["f1-score"]}
    with open(os.path.join(SAVED_DIR, "metrics.json"), "w") as fh:
        json.dump(metrics, fh, indent=2)
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
