"""All SQLAlchemy models (one file keeps it beginner friendly)."""
from datetime import datetime, date
from werkzeug.security import generate_password_hash, check_password_hash
from extensions import db


class TimestampMixin:
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)


class User(db.Model, TimestampMixin):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    profile = db.relationship("UserProfile", uselist=False, back_populates="user", cascade="all, delete-orphan")

    def set_password(self, raw):
        self.password_hash = generate_password_hash(raw)  # salted hash, never plain text

    def check_password(self, raw):
        return check_password_hash(self.password_hash, raw)


class UserProfile(db.Model, TimestampMixin):
    __tablename__ = "user_profiles"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    age = db.Column(db.Integer, nullable=False)
    gender = db.Column(db.String(10), nullable=False)  # male / female / other
    height_cm = db.Column(db.Float, nullable=False)
    weight_kg = db.Column(db.Float, nullable=False)
    activity_level = db.Column(db.String(20), nullable=False)
    goal = db.Column(db.String(20), nullable=False)
    diet_preference = db.Column(db.String(20), nullable=False)
    allergies = db.Column(db.String(300), default="")
    medical_conditions = db.Column(db.String(500), default="")
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    user = db.relationship("User", back_populates="profile")
    __table_args__ = (
        db.CheckConstraint("age BETWEEN 10 AND 100", name="ck_age"),
        db.CheckConstraint("height_cm BETWEEN 100 AND 250", name="ck_height"),
        db.CheckConstraint("weight_kg BETWEEN 25 AND 300", name="ck_weight"),
    )


class WeightLog(db.Model, TimestampMixin):
    __tablename__ = "weight_logs"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    weight_kg = db.Column(db.Float, nullable=False)
    log_date = db.Column(db.Date, default=date.today, nullable=False)


class FoodItem(db.Model):
    """Nutrition values are stored PER ONE SERVING (serving_g grams)."""
    __tablename__ = "food_items"
    id = db.Column(db.Integer, primary_key=True)
    slug = db.Column(db.String(80), unique=True, nullable=False, index=True)  # matches ML class name
    name = db.Column(db.String(120), nullable=False, index=True)
    cuisine = db.Column(db.String(30))
    category = db.Column(db.String(30))  # main, snack, dessert, drink, fried ...
    diet_type = db.Column(db.String(10), nullable=False)  # vegan / veg / egg / nonveg
    meal_types = db.Column(db.String(80), default="")  # comma list: breakfast,lunch,snack,dinner
    allergens = db.Column(db.String(120), default="")  # comma list: gluten,dairy,nuts,egg,fish,soy
    serving_desc = db.Column(db.String(60))
    serving_g = db.Column(db.Float, nullable=False)
    calories = db.Column(db.Float, nullable=False)
    protein = db.Column(db.Float, nullable=False)
    carbs = db.Column(db.Float, nullable=False)
    fat = db.Column(db.Float, nullable=False)
    fibre = db.Column(db.Float, default=0)
    source = db.Column(db.String(120))

    def to_dict(self):
        return {c: getattr(self, c) for c in (
            "id", "slug", "name", "cuisine", "category", "diet_type", "serving_desc",
            "serving_g", "calories", "protein", "carbs", "fat", "fibre", "source")}


class FoodRecognitionHistory(db.Model, TimestampMixin):
    __tablename__ = "food_recognition_history"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    predicted_label = db.Column(db.String(80), nullable=False)
    confidence = db.Column(db.Float, nullable=False)
    top_predictions = db.Column(db.JSON)
    food_item_id = db.Column(db.Integer, db.ForeignKey("food_items.id"))  # matched food
    corrected_food_id = db.Column(db.Integer, db.ForeignKey("food_items.id"))  # user correction


class FoodDiary(db.Model, TimestampMixin):
    __tablename__ = "food_diary"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    food_item_id = db.Column(db.Integer, db.ForeignKey("food_items.id"), nullable=False)
    meal_type = db.Column(db.String(10), nullable=False)
    quantity = db.Column(db.Float, nullable=False)  # number of servings
    calories = db.Column(db.Float, nullable=False)
    protein = db.Column(db.Float, nullable=False)
    carbs = db.Column(db.Float, nullable=False)
    fat = db.Column(db.Float, nullable=False)
    fibre = db.Column(db.Float, default=0)
    entry_date = db.Column(db.Date, default=date.today, nullable=False, index=True)
    food = db.relationship("FoodItem")
    __table_args__ = (
        db.CheckConstraint("quantity > 0", name="ck_diary_qty"),
        db.CheckConstraint("meal_type IN ('breakfast','lunch','snack','dinner')", name="ck_diary_meal"),
    )


class MealPlan(db.Model, TimestampMixin):
    __tablename__ = "meal_plans"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    plan_date = db.Column(db.Date, default=date.today, nullable=False)
    target_calories = db.Column(db.Integer, nullable=False)
    items = db.relationship("MealPlanItem", cascade="all, delete-orphan", back_populates="plan")


class MealPlanItem(db.Model):
    __tablename__ = "meal_plan_items"
    id = db.Column(db.Integer, primary_key=True)
    plan_id = db.Column(db.Integer, db.ForeignKey("meal_plans.id", ondelete="CASCADE"), nullable=False)
    meal_type = db.Column(db.String(10), nullable=False)
    food_item_id = db.Column(db.Integer, db.ForeignKey("food_items.id"), nullable=False)
    quantity = db.Column(db.Float, nullable=False)
    calories = db.Column(db.Float, nullable=False)
    protein = db.Column(db.Float, nullable=False)
    carbs = db.Column(db.Float, nullable=False)
    fat = db.Column(db.Float, nullable=False)
    plan = db.relationship("MealPlan", back_populates="items")
    food = db.relationship("FoodItem")


class WeeklyReport(db.Model, TimestampMixin):
    __tablename__ = "weekly_reports"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    week_start = db.Column(db.Date, nullable=False)
    week_end = db.Column(db.Date, nullable=False)
    summary = db.Column(db.JSON, nullable=False)
    __table_args__ = (db.UniqueConstraint("user_id", "week_end", name="uq_report_user_week"),)
