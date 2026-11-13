import re
from flask import jsonify

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
MEALS = ("breakfast", "lunch", "snack", "dinner")


def error(message, status=400):
    return jsonify({"error": message}), status


def to_float(value, name, minimum=None, maximum=None):
    try:
        v = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{name} must be a number")
    if minimum is not None and v < minimum:
        raise ValueError(f"{name} must be at least {minimum}")
    if maximum is not None and v > maximum:
        raise ValueError(f"{name} must be at most {maximum}")
    return v
