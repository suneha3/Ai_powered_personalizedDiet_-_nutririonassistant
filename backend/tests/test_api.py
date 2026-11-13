from datetime import date
from models import FoodItem
from services import recommender
from services.nutrition import scale
from tests.conftest import PROFILE


def test_register_login_and_me(client):
    r = client.post("/api/auth/register", json={"full_name": "A B", "email": "a@b.com", "password": "password123"})
    assert r.status_code == 201
    assert client.post("/api/auth/register", json={"full_name": "A B", "email": "a@b.com", "password": "password123"}).status_code == 409
    assert client.post("/api/auth/register", json={"full_name": "A B", "email": "bad", "password": "password123"}).status_code == 400
    assert client.post("/api/auth/login", json={"email": "a@b.com", "password": "wrong-pass"}).status_code == 401
    token = client.post("/api/auth/login", json={"email": "a@b.com", "password": "password123"}).get_json()["token"]
    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200 and me.get_json()["user"]["email"] == "a@b.com"


def test_password_is_hashed(app, client):
    from models import User
    client.post("/api/auth/register", json={"full_name": "A B", "email": "h@b.com", "password": "password123"})
    assert "password123" not in User.query.filter_by(email="h@b.com").first().password_hash


def test_protected_routes_require_token(client):
    assert client.get("/api/profile").status_code == 401
    assert client.get("/api/diary").status_code == 401


def test_profile_metrics(client, auth):
    p = client.get("/api/profile", headers=auth).get_json()
    assert p["metrics"]["bmi"] == 22.9 and p["metrics"]["bmr"] == 1674
    bad = client.put("/api/profile", json={**PROFILE, "height_cm": 5}, headers=auth)
    assert bad.status_code == 400


def test_nutrition_calculate_scales(app, client, auth):
    idli = FoodItem.query.filter_by(slug="idli").first()
    r = client.post("/api/nutrition/calculate", json={"food_id": idli.id, "quantity": 2}, headers=auth).get_json()
    assert r["nutrition"]["calories"] == idli.calories * 2
    assert scale(idli, 0.5)["protein"] == round(idli.protein * 0.5, 1)
    assert client.post("/api/nutrition/calculate", json={"food_id": idli.id, "quantity": -1}, headers=auth).status_code == 400


def test_food_search(client, auth):
    r = client.get("/api/nutrition/food?q=paneer", headers=auth).get_json()
    assert len(r) >= 2 and all("paneer" in f["name"].lower() for f in r)


def test_diary_crud_and_dashboard(app, client, auth):
    idli = FoodItem.query.filter_by(slug="idli").first()
    r = client.post("/api/diary", json={"food_item_id": idli.id, "meal_type": "breakfast", "quantity": 2}, headers=auth)
    assert r.status_code == 201
    eid = r.get_json()["id"]
    day = client.get("/api/diary", headers=auth).get_json()
    assert day["totals"]["calories"] == idli.calories * 2
    upd = client.put(f"/api/diary/{eid}", json={"quantity": 3}, headers=auth).get_json()
    assert upd["calories"] == idli.calories * 3
    dash = client.get("/api/dashboard/summary", headers=auth).get_json()
    assert dash["today"]["calories"] == idli.calories * 3 and dash["has_data"]
    assert dash["today"]["remaining"] == round(dash["metrics"]["target_calories"] - idli.calories * 3, 1)
    rep = client.get("/api/reports/weekly", headers=auth).get_json()
    assert rep["top_foods"][0]["name"] == idli.name and rep["days_logged"] == 1
    assert client.delete(f"/api/diary/{eid}", headers=auth).status_code == 200
    assert client.get("/api/diary", headers=auth).get_json()["entries"] == []


def test_diary_is_user_specific(client, auth):
    idli = FoodItem.query.filter_by(slug="idli").first()
    eid = client.post("/api/diary", json={"food_item_id": idli.id, "meal_type": "lunch", "quantity": 1}, headers=auth).get_json()["id"]
    other = client.post("/api/auth/register", json={"full_name": "Other", "email": "o@x.com", "password": "password123"}).get_json()["token"]
    h2 = {"Authorization": f"Bearer {other}"}
    assert client.delete(f"/api/diary/{eid}", headers=h2).status_code == 404


def test_predict_requires_image_and_reports_missing_model(client, auth, monkeypatch):
    assert client.post("/api/food/predict", headers=auth).status_code == 400
    from routes import food as food_routes
    from services.recognition import ModelUnavailable

    def boom(*a, **k):
        raise ModelUnavailable("no saved model")
    monkeypatch.setattr(food_routes, "predict_image", boom)
    import io
    r = client.post("/api/food/predict", headers=auth, data={"image": (io.BytesIO(b"x"), "a.jpg")},
                    content_type="multipart/form-data")
    assert r.status_code == 503


def test_predict_links_to_nutrition_db(client, auth, monkeypatch):
    """Tests the API wiring only (the real model is trained separately)."""
    from routes import food as food_routes
    monkeypatch.setattr(food_routes, "predict_image", lambda b, top_k=3: [
        {"label": "samosa", "confidence": 0.8}, {"label": "unknown_dish", "confidence": 0.1}])
    import io
    r = client.post("/api/food/predict", headers=auth, data={"image": (io.BytesIO(b"x"), "a.jpg")},
                    content_type="multipart/form-data").get_json()
    assert r["predictions"][0]["food"]["slug"] == "samosa" and r["predictions"][1]["food"] is None


def test_meal_plan_respects_diet_and_allergies(app, client, auth):
    r = client.post("/api/meal-plan/generate", headers=auth)
    assert r.status_code == 201
    plan = r.get_json()
    assert set(plan["meals"]) == {"breakfast", "lunch", "snack", "dinner"}
    ids = [i["food_item_id"] for m in plan["meals"].values() for i in m]
    assert ids
    for fid in ids:
        f = FoodItem.query.get(fid)
        assert f.diet_type in ("vegan", "veg")          # vegetarian profile
        assert "nuts" not in (f.allergens or "")        # nut allergy
    one = client.post("/api/meal-plan/generate", json={"meal_type": "dinner"}, headers=auth)
    assert one.status_code == 201
    assert client.get("/api/meal-plan", headers=auth).get_json()["plan_date"] == date.today().isoformat()


def test_vegan_filter_logic(app):
    class P: diet_preference = "vegan"; allergies = "soy"; medical_conditions = "diabetes"
    for meal in ("breakfast", "lunch", "snack", "dinner"):
        for f in recommender.eligible_foods(P, meal):
            assert f.diet_type == "vegan" and "soy" not in f.allergens and f.category != "dessert"
