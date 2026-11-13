import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import pytest
from app import create_app
from config import TestConfig
from extensions import db
from services.seed import seed_foods


@pytest.fixture()
def app():
    app = create_app(TestConfig)
    with app.app_context():
        db.create_all()
        seed_foods()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


PROFILE = {"age": 25, "gender": "male", "height_cm": 175, "weight_kg": 70, "activity_level": "moderate",
           "goal": "maintenance", "diet_preference": "vegetarian", "allergies": "nuts", "medical_conditions": ""}


@pytest.fixture()
def auth(client):
    r = client.post("/api/auth/register", json={"full_name": "Test User", "email": "t@example.com", "password": "password123"})
    h = {"Authorization": f"Bearer {r.get_json()['token']}"}
    assert client.put("/api/profile", json=PROFILE, headers=h).status_code == 200
    return h
