from datetime import date
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db
from models import User, UserProfile, WeightLog
from utils.validators import error, to_float
from utils.calc import health_metrics, ACTIVITY, GOAL_ADJUST

bp = Blueprint("profile", __name__, url_prefix="/api/profile")
GENDERS = ("male", "female", "other")
DIETS = ("vegetarian", "vegan", "eggetarian", "non_vegetarian")


def serialize(user):
    p = user.profile
    if not p:
        return {"full_name": user.full_name, "email": user.email, "profile_complete": False}
    return {"full_name": user.full_name, "email": user.email, "profile_complete": True, "age": p.age,
            "gender": p.gender, "height_cm": p.height_cm, "weight_kg": p.weight_kg,
            "activity_level": p.activity_level, "goal": p.goal, "diet_preference": p.diet_preference,
            "allergies": p.allergies, "medical_conditions": p.medical_conditions, "metrics": health_metrics(p)}


@bp.get("")
@jwt_required()
def get_profile():
    return jsonify(serialize(db.session.get(User, int(get_jwt_identity()))))


@bp.put("")
@jwt_required()
def update_profile():
    user = db.session.get(User, int(get_jwt_identity()))
    d = request.get_json(silent=True) or {}
    try:
        age = int(to_float(d.get("age"), "Age", 10, 100))
        height = to_float(d.get("height_cm"), "Height", 100, 250)
        weight = to_float(d.get("weight_kg"), "Weight", 25, 300)
    except ValueError as e:
        return error(str(e))
    if d.get("gender") not in GENDERS:
        return error("Gender must be male, female or other")
    if d.get("activity_level") not in ACTIVITY:
        return error("Invalid activity level")
    if d.get("goal") not in GOAL_ADJUST:
        return error("Invalid fitness goal")
    if d.get("diet_preference") not in DIETS:
        return error("Invalid dietary preference")
    if d.get("full_name") and len(d["full_name"].strip()) >= 2:
        user.full_name = d["full_name"].strip()
    p = user.profile or UserProfile(user=user)
    old_weight = p.weight_kg if user.profile else None
    p.age, p.gender, p.height_cm, p.weight_kg = age, d["gender"], height, weight
    p.activity_level, p.goal, p.diet_preference = d["activity_level"], d["goal"], d["diet_preference"]
    p.allergies = (d.get("allergies") or "")[:300]
    p.medical_conditions = (d.get("medical_conditions") or "")[:500]
    db.session.add(p)
    if old_weight != weight:  # keep a weight history for progress charts
        db.session.add(WeightLog(user_id=user.id, weight_kg=weight, log_date=date.today()))
    db.session.commit()
    return jsonify(serialize(user))
