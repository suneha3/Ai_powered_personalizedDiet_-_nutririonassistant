from utils import calc


def test_bmi():
    assert calc.bmi(70, 175) == 22.9
    assert calc.bmi_category(22.9) == "Normal"
    assert calc.bmi_category(17) == "Underweight"
    assert calc.bmi_category(31) == "Obese"


def test_bmr_mifflin():
    assert calc.bmr(70, 175, 25, "male") == 1674     # 700 + 1093.75 - 125 + 5 = 1673.75
    assert calc.bmr(60, 165, 30, "female") == 1320   # 600 + 1031.25 - 150 - 161 = 1320.25


def test_tdee_and_goal():
    t = calc.tdee(1674, "moderate")
    assert t == 2595
    assert calc.target_calories(t, "weight_loss", "male") == 2095
    assert calc.target_calories(1300, "weight_loss", "female") == 1200  # safety floor


def test_macros_sum_close_to_calories():
    m = calc.macro_targets(2000, "muscle_building", 70)
    assert m["protein"] == 126
    kcal = m["protein"] * 4 + m["carbs"] * 4 + m["fat"] * 9
    assert abs(kcal - 2000) < 15
