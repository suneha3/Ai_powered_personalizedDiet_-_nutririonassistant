from datetime import date, timedelta
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db
from models import FoodDiary, FoodItem, FoodRecognitionHistory
from services.nutrition import scale
from services.reports import daily_totals
from utils.validators import error, to_float, MEALS

bp = Blueprint("diary", __name__, url_prefix="/api/diary")


def parse_date(s):
    try:
        return date.fromisoformat(s) if s else date.today()
    except ValueError:
        raise ValueError("Date must be YYYY-MM-DD")


def entry_dict(e):
    return {"id": e.id, "food_item_id": e.food_item_id, "food_name": e.food.name, "meal_type": e.meal_type,
            "quantity": e.quantity, "serving_desc": e.food.serving_desc, "calories": e.calories,
            "protein": e.protein, "carbs": e.carbs, "fat": e.fat, "fibre": e.fibre, "entry_date": e.entry_date.isoformat()}


def apply_nutrition(entry, food, qty):
    n = scale(food, qty)
    entry.quantity, entry.calories, entry.protein = qty, n["calories"], n["protein"]
    entry.carbs, entry.fat, entry.fibre = n["carbs"], n["fat"], n["fibre"]


@bp.get("")
@jwt_required()
def list_entries():
    uid = int(get_jwt_identity())
    try:
        day = parse_date(request.args.get("date"))
    except ValueError as e:
        return error(str(e))
    entries = FoodDiary.query.filter_by(user_id=uid, entry_date=day).order_by(FoodDiary.created_at).all()
    totals = {k: round(sum(getattr(e, k) for e in entries), 1) for k in ("calories", "protein", "carbs", "fat", "fibre")}
    return jsonify({"date": day.isoformat(), "entries": [entry_dict(e) for e in entries], "totals": totals})


@bp.get("/history")
@jwt_required()
def history():
    days = min(request.args.get("days", 30, type=int), 180)
    end = date.today()
    rows = daily_totals(int(get_jwt_identity()), end - timedelta(days=days - 1), end)
    return jsonify([r for r in reversed(rows) if r["calories"] > 0])


@bp.post("")
@jwt_required()
def add_entry():
    uid = int(get_jwt_identity())
    d = request.get_json(silent=True) or {}
    food = db.session.get(FoodItem, d.get("food_item_id") or 0)
    if not food:
        return error("Food not found", 404)
    if d.get("meal_type") not in MEALS:
        return error("meal_type must be breakfast, lunch, snack or dinner")
    try:
        qty = to_float(d.get("quantity", 1), "Quantity", 0.1, 20)
        day = parse_date(d.get("entry_date"))
    except ValueError as e:
        return error(str(e))
    entry = FoodDiary(user_id=uid, food_item_id=food.id, meal_type=d["meal_type"], entry_date=day)
    apply_nutrition(entry, food, qty)
    db.session.add(entry)
    rid = d.get("recognition_id")  # link a user correction back to the recognition record
    if rid:
        rec = FoodRecognitionHistory.query.filter_by(id=rid, user_id=uid).first()
        if rec and rec.food_item_id != food.id:
            rec.corrected_food_id = food.id
    db.session.commit()
    return jsonify(entry_dict(entry)), 201


@bp.put("/<int:entry_id>")
@jwt_required()
def update_entry(entry_id):
    entry = FoodDiary.query.filter_by(id=entry_id, user_id=int(get_jwt_identity())).first()
    if not entry:
        return error("Entry not found", 404)
    d = request.get_json(silent=True) or {}
    try:
        qty = to_float(d.get("quantity", entry.quantity), "Quantity", 0.1, 20)
    except ValueError as e:
        return error(str(e))
    if d.get("meal_type"):
        if d["meal_type"] not in MEALS:
            return error("Invalid meal_type")
        entry.meal_type = d["meal_type"]
    apply_nutrition(entry, entry.food, qty)
    db.session.commit()
    return jsonify(entry_dict(entry))


@bp.delete("/<int:entry_id>")
@jwt_required()
def delete_entry(entry_id):
    entry = FoodDiary.query.filter_by(id=entry_id, user_id=int(get_jwt_identity())).first()
    if not entry:
        return error("Entry not found", 404)
    db.session.delete(entry)
    db.session.commit()
    return jsonify({"deleted": entry_id})
