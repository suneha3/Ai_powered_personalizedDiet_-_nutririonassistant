from models import FoodItem

FIELDS = ("calories", "protein", "carbs", "fat", "fibre")


def scale(food, quantity):
    """Nutrition for `quantity` servings of `food` (values are stored per serving)."""
    out = {f: round((getattr(food, f) or 0) * quantity, 1) for f in FIELDS}
    out["quantity"] = quantity
    out["total_grams"] = round(food.serving_g * quantity)
    return out


def search_foods(q, limit=15):
    q = (q or "").strip()
    query = FoodItem.query
    if q:
        query = query.filter(FoodItem.name.ilike(f"%{q}%") | FoodItem.slug.ilike(f"%{q.replace(' ', '_')}%"))
    return query.order_by(FoodItem.name).limit(limit).all()
