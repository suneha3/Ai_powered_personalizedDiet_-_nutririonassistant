from datetime import date
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db
from models import User, MealPlan, MealPlanItem
from services import recommender
from services.nutrition import scale
from utils.validators import error, MEALS

bp = Blueprint("mealplan", __name__, url_prefix="/api/meal-plan")


def plan_dict(plan):
    meals = {m: [] for m in MEALS}
    for it in plan.items:
        meals[it.meal_type].append({"id": it.id, "food_item_id": it.food_item_id, "name": it.food.name,
                                    "serving_desc": it.food.serving_desc, "quantity": it.quantity,
                                    "calories": it.calories, "protein": it.protein, "carbs": it.carbs, "fat": it.fat})
    total = round(sum(i.calories for i in plan.items))
    return {"id": plan.id, "plan_date": plan.plan_date.isoformat(), "target_calories": plan.target_calories,
            "planned_calories": total, "meals": meals,
            "note": "Suggestions are general healthy-eating ideas, not a medical diet."}


def current_plan(uid):
    return MealPlan.query.filter_by(user_id=uid).order_by(MealPlan.created_at.desc(), MealPlan.id.desc()).first()


@bp.post("/generate")
@jwt_required()
def generate():
    uid = int(get_jwt_identity())
    user = db.session.get(User, uid)
    if not user.profile:
        return error("Complete your health profile first", 400)
    meal = (request.get_json(silent=True) or {}).get("meal_type")
    if meal and meal not in MEALS:
        return error("Invalid meal_type")
    target, new = recommender.generate(user.profile, [meal] if meal else None)
    plan = current_plan(uid) if meal else None  # regenerate one meal inside the latest plan
    if not plan or plan.plan_date != date.today():
        plan = MealPlan(user_id=uid, plan_date=date.today(), target_calories=target)
        db.session.add(plan)
        if meal:  # no plan today: build the full thing instead
            target, new = recommender.generate(user.profile)
            meal = None
    if meal:
        plan.items = [i for i in plan.items if i.meal_type != meal]
    for mtype, items in new.items():
        for it in items:
            n = scale(it["food"], it["quantity"])
            plan.items.append(MealPlanItem(meal_type=mtype, food_item_id=it["food"].id, quantity=it["quantity"],
                                           calories=n["calories"], protein=n["protein"], carbs=n["carbs"], fat=n["fat"]))
    db.session.commit()
    if not plan.items:
        return error("No foods match your diet preference and allergies. Try editing your profile.", 422)
    return jsonify(plan_dict(plan)), 201


@bp.get("")
@jwt_required()
def get_plan():
    plan = current_plan(int(get_jwt_identity()))
    return jsonify(plan_dict(plan) if plan else None)
