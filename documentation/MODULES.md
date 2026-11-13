# How each module works (for your project guide)

1. **Authentication** – `routes/auth.py`. Passwords are hashed with Werkzeug (salted PBKDF2/scrypt). Login returns a JWT; Axios attaches it to each request; protected React routes check the user.
2. **Health profile** – `routes/profile.py`, `utils/calc.py`. Validates inputs, stores them in `user_profiles`, logs weight changes in `weight_logs`, computes BMI/BMR/TDEE/targets on demand (never stored, so always consistent).
3. **Food recognition** – `ml_model/`. `prepare_dataset.py` builds class folders → `train.py` (MobileNetV2 transfer learning, 2 phases) → `evaluate.py` (accuracy, top-3, precision/recall/F1, confusion matrix) → `predict.py` (loaded by Flask). `routes/food.py` stores each prediction in `food_recognition_history`.
4. **Nutrition** – `food_items` stores per-serving values. `services/nutrition.py` multiplies by servings. Prediction labels link to foods through `slug`.
5. **Diary** – `routes/diary.py`. Each entry stores the computed nutrition for its quantity; editing quantity recalculates from the food record. All queries filter by the logged-in user.
6. **Meal recommender** – `services/recommender.py`. Filter by diet/allergy/condition rules → split daily calories (25/35/10/30 %) → choose foods (protein-dense for loss/muscle) → pick serving size. Explainable rule-based logic (not a trained recommender – say so in your report).
7. **Dashboard & reports** – `routes/dashboard.py`, `services/reports.py`. SQL `SUM … GROUP BY date` over `food_diary`; weekly summaries are saved in `weekly_reports`.
8. **Frontend** – pages call the API through `services/api.js`; shared components: `NutritionCard`, `FoodPicker`, `ProfileForm`.

## Ideas for future work (mention in your report)
Portion estimation from images, barcode scanning, larger IFCT/USDA import, regional dishes, a learned recommender, dietitian review.
