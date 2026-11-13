"""Health calculations. These are GENERAL ESTIMATES, not medical advice.

BMR : Mifflin-St Jeor equation (widely used for adults)
      men   = 10*kg + 6.25*cm - 5*age + 5
      women = 10*kg + 6.25*cm - 5*age - 161
      other = average of the two (-78)
TDEE: BMR x activity multiplier (standard activity factors)
"""

ACTIVITY = {"sedentary": 1.2, "light": 1.375, "moderate": 1.55, "active": 1.725, "very_active": 1.9}
GOAL_ADJUST = {"weight_loss": -500, "weight_gain": 400, "maintenance": 0, "muscle_building": 300}
PROTEIN_PER_KG = {"weight_loss": 1.6, "weight_gain": 1.2, "maintenance": 1.0, "muscle_building": 1.8}
MIN_CALORIES = {"male": 1500, "female": 1200, "other": 1200}  # safety floor


def bmi(weight_kg, height_cm):
    m = height_cm / 100.0
    return round(weight_kg / (m * m), 1)


def bmi_category(value):
    if value < 18.5:
        return "Underweight"
    if value < 25:
        return "Normal"
    if value < 30:
        return "Overweight"
    return "Obese"


def bmr(weight_kg, height_cm, age, gender):
    base = 10 * weight_kg + 6.25 * height_cm - 5 * age
    offset = {"male": 5, "female": -161}.get(gender, -78)
    return round(base + offset)


def tdee(bmr_value, activity_level):
    return round(bmr_value * ACTIVITY[activity_level])


def target_calories(tdee_value, goal, gender="other"):
    return max(round(tdee_value + GOAL_ADJUST[goal]), MIN_CALORIES.get(gender, 1200))


def macro_targets(calories, goal, weight_kg):
    protein = round(PROTEIN_PER_KG[goal] * weight_kg)
    fat = round(calories * 0.25 / 9)
    carbs = max(round((calories - protein * 4 - fat * 9) / 4), 0)
    return {"protein": protein, "carbs": carbs, "fat": fat}


def health_metrics(profile):
    b = bmi(profile.weight_kg, profile.height_cm)
    r = bmr(profile.weight_kg, profile.height_cm, profile.age, profile.gender)
    t = tdee(r, profile.activity_level)
    cal = target_calories(t, profile.goal, profile.gender)
    return {
        "bmi": b, "bmi_category": bmi_category(b), "bmr": r, "tdee": t,
        "target_calories": cal,
        "macro_targets": macro_targets(cal, profile.goal, profile.weight_kg),
        "disclaimer": "General estimates only, not medical advice. Consult a doctor or registered dietitian.",
    }
