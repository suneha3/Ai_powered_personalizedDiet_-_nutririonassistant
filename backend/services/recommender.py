"""Rule-based meal recommender (explainable, suitable for a student project).

Steps: filter foods by diet preference, allergies and simple condition rules ->
split daily calories across meals -> pick foods (protein-dense first for loss/muscle
goals) -> choose a serving quantity that approaches the meal's calorie share.
"""
import random
from models import FoodItem
from utils.calc import health_metrics

MEAL_SPLIT = {"breakfast": 0.25, "lunch": 0.35, "snack": 0.10, "dinner": 0.30}
ITEMS_PER_MEAL = {"breakfast": 2, "lunch": 2, "snack": 1, "dinner": 2}
ALLOWED = {
    "vegan": {"vegan"},
    "vegetarian": {"vegan", "veg"},
    "eggetarian": {"vegan", "veg", "egg"},
    "non_vegetarian": {"vegan", "veg", "egg", "nonveg"},
}


def parse_list(text):
    return [t.strip().lower() for t in (text or "").replace(";", ",").split(",") if t.strip()]


def eligible_foods(profile, meal_type):
    allowed = ALLOWED.get(profile.diet_preference, ALLOWED["non_vegetarian"])
    allergies = parse_list(profile.allergies)
    conditions = " ".join(parse_list(profile.medical_conditions))
    result = []
    for f in FoodItem.query.all():
        if f.diet_type not in allowed or meal_type not in (f.meal_types or "").split(","):
            continue
        tags = (f.allergens or "").lower()
        if any(a in tags or a in f.name.lower() for a in allergies):
            continue
        # Conservative generic rules (NOT treatment): limit sweets / fried food for common conditions.
        if any(k in conditions for k in ("diabet", "sugar")) and f.category == "dessert":
            continue
        if any(k in conditions for k in ("heart", "cholesterol", "pressure", "hypertension")) and f.category == "fried":
            continue
        result.append(f)
    return result


def round_half(x):
    return max(0.5, min(3.0, round(x * 2) / 2))


def pick_meal(profile, meal_type, calorie_target, rng=random):
    foods = eligible_foods(profile, meal_type)
    if not foods:
        return []
    if profile.goal in ("weight_loss", "muscle_building"):
        foods.sort(key=lambda f: f.protein / max(f.calories, 1), reverse=True)
        foods = foods[: max(3, int(len(foods) * 0.6))]
    n = min(ITEMS_PER_MEAL[meal_type], len(foods))
    share = calorie_target / n
    return [{"food": f, "quantity": round_half(share / max(f.calories, 1))} for f in rng.sample(foods, n)]


def generate(profile, meals=None, rng=random):
    target = health_metrics(profile)["target_calories"]
    plan = {m: pick_meal(profile, m, target * MEAL_SPLIT[m], rng) for m in (meals or MEAL_SPLIT)}
    return target, plan
