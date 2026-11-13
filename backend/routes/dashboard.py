from datetime import date, timedelta
from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db
from models import User, FoodDiary
from routes.diary import entry_dict
from services.reports import daily_totals, weight_series, build_weekly
from utils.calc import health_metrics
from utils.validators import error

dash = Blueprint("dashboard", __name__, url_prefix="/api/dashboard")
reports = Blueprint("reports", __name__, url_prefix="/api/reports")


@dash.get("/summary")
@jwt_required()
def summary():
    uid = int(get_jwt_identity())
    user = db.session.get(User, uid)
    if not user.profile:
        return error("Complete your health profile first", 400)
    m = health_metrics(user.profile)
    today = date.today()
    week = daily_totals(uid, today - timedelta(days=6), today)
    t = week[-1]
    recent = FoodDiary.query.filter_by(user_id=uid).order_by(FoodDiary.created_at.desc()).limit(6).all()
    return jsonify({
        "metrics": m,
        "today": {**t, "remaining": round(m["target_calories"] - t["calories"], 1)},
        "week": week,
        "weight": weight_series(uid, today - timedelta(days=90), today),
        "recent_meals": [entry_dict(e) for e in recent],
        "has_data": FoodDiary.query.filter_by(user_id=uid).count() > 0,
    })


@reports.get("/weekly")
@jwt_required()
def weekly():
    user = db.session.get(User, int(get_jwt_identity()))
    if not user.profile:
        return error("Complete your health profile first", 400)
    return jsonify(build_weekly(user))
