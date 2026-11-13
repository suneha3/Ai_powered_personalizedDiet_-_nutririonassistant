from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db
from models import FoodItem, FoodRecognitionHistory
from services.recognition import predict_image, ModelUnavailable
from utils.validators import error

bp = Blueprint("food", __name__, url_prefix="/api/food")
ALLOWED_EXT = {"jpg", "jpeg", "png", "webp"}


@bp.post("/predict")
@jwt_required()
def predict():
    file = request.files.get("image")
    if not file or not file.filename:
        return error("Upload an image in the 'image' field")
    if file.filename.rsplit(".", 1)[-1].lower() not in ALLOWED_EXT:
        return error("Only JPG, PNG or WEBP images are supported")
    try:
        preds = predict_image(file.read(), top_k=3)
    except ModelUnavailable as exc:
        return error(f"Food recognition model is not available: {exc}. Train it first (see README).", 503)
    except ValueError as exc:
        return error(str(exc))
    results = []
    for p in preds:
        food = FoodItem.query.filter_by(slug=p["label"]).first()
        results.append({"label": p["label"], "confidence": p["confidence"], "food": food.to_dict() if food else None})
    top = results[0]
    rec = FoodRecognitionHistory(user_id=int(get_jwt_identity()), predicted_label=top["label"],
                                 confidence=top["confidence"], top_predictions=preds,
                                 food_item_id=top["food"]["id"] if top["food"] else None)
    db.session.add(rec)
    db.session.commit()
    return jsonify({"recognition_id": rec.id, "predictions": results,
                    "note": "Predictions are model estimates. Check the food and serving size before saving."})


@bp.get("/history")
@jwt_required()
def history():
    rows = (FoodRecognitionHistory.query.filter_by(user_id=int(get_jwt_identity()))
            .order_by(FoodRecognitionHistory.created_at.desc()).limit(50).all())
    return jsonify([{"id": r.id, "label": r.predicted_label, "confidence": r.confidence,
                     "corrected_food_id": r.corrected_food_id, "created_at": r.created_at.isoformat()} for r in rows])
