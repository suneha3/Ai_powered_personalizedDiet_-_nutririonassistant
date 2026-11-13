import csv
import os
from extensions import db
from models import FoodItem

CSV_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "foods.csv")
NUMERIC = ("serving_g", "calories", "protein", "carbs", "fat", "fibre")


def seed_foods(path=CSV_PATH):
    """Insert/update foods from the curated CSV. Safe to run repeatedly."""
    count = 0
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            food = FoodItem.query.filter_by(slug=row["slug"]).first() or FoodItem(slug=row["slug"])
            for k, v in row.items():
                setattr(food, k, float(v) if k in NUMERIC else v)
            db.session.add(food)
            count += 1
    db.session.commit()
    return count
