from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from extensions import db
from models import FoodItem
from services.nutrition import scale, search_foods
from utils.validators import error, to_float

bp = Blueprint("nutrition", __name__, url_prefix="/api/nutrition")
NOTE = "Estimates only. Real values depend on portion size and recipe ingredients."


@bp.get("/food")
@jwt_required()
def food():
    fid = request.args.get("id", type=int)
    if fid:
        f = db.session.get(FoodItem, fid)
        return jsonify(f.to_dict()) if f else error("Food not found", 404)
    return jsonify([f.to_dict() for f in search_foods(request.args.get("q"))])


@bp.post("/calculate")
@jwt_required()
def calculate():
    d = request.get_json(silent=True) or {}
    f = db.session.get(FoodItem, d.get("food_id") or 0)
    if not f:
        return error("Food not found", 404)
    try:
        qty = to_float(d.get("quantity", 1), "Quantity", 0.1, 20)
    except ValueError as e:
        return error(str(e))
    return jsonify({"food": f.to_dict(), "nutrition": scale(f, qty), "note": NOTE})
