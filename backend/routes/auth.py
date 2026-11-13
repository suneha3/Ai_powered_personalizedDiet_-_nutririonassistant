from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from extensions import db
from models import User
from utils.validators import EMAIL_RE, error
from utils.calc import health_metrics

bp = Blueprint("auth", __name__, url_prefix="/api/auth")


def user_payload(user):
    data = {"id": user.id, "full_name": user.full_name, "email": user.email,
            "profile_complete": user.profile is not None}
    if user.profile:
        data["metrics"] = health_metrics(user.profile)
    return data


@bp.post("/register")
def register():
    d = request.get_json(silent=True) or {}
    name, email, pw = (d.get("full_name") or "").strip(), (d.get("email") or "").strip().lower(), d.get("password") or ""
    if len(name) < 2:
        return error("Full name is required")
    if not EMAIL_RE.match(email):
        return error("Enter a valid email address")
    if len(pw) < 8:
        return error("Password must be at least 8 characters")
    if User.query.filter_by(email=email).first():
        return error("An account with this email already exists", 409)
    user = User(full_name=name, email=email)
    user.set_password(pw)
    db.session.add(user)
    db.session.commit()
    token = create_access_token(identity=str(user.id))
    return jsonify({"token": token, "user": user_payload(user)}), 201


@bp.post("/login")
def login():
    d = request.get_json(silent=True) or {}
    user = User.query.filter_by(email=(d.get("email") or "").strip().lower()).first()
    if not user or not user.check_password(d.get("password") or ""):
        return error("Invalid email or password", 401)
    return jsonify({"token": create_access_token(identity=str(user.id)), "user": user_payload(user)})


@bp.get("/me")
@jwt_required()
def me():
    user = db.session.get(User, int(get_jwt_identity()))
    if not user:
        return error("User not found", 404)
    return jsonify({"user": user_payload(user)})
