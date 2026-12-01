# NutriAI – AI-Powered Personalized Diet & Nutrition Assistant

University IROP project. Full-stack web app: **React + Vite + Tailwind** frontend, **Flask + SQLAlchemy + JWT** backend,
**PostgreSQL** database and a **TensorFlow/Keras MobileNetV2** food-image classifier.

> ## Honest project status (read first)
> * All source code is written and the Python/JSX files were syntax-checked.
> * **Deployed build uses a pretrained Food-101 model (Swin, ONNX int8) as a stopgap**; it knows 101 international dishes and only 20 of them have nutrition data in `foods.csv` (others ask the user to search manually). Indian dishes need the custom model below.
> * **The custom food-recognition model is NOT included or trained.** You must download datasets and run `train.py` yourself
>   (steps below). Until then `/api/food/predict` returns a clear *503 "model not available"* message. No fake predictions exist anywhere.
> * **Accuracy numbers:** only quote values from `ml_model/saved_model/metrics.json` after you run `evaluate.py`.
> * The automated tests, `npm install`, and the full app were **not executed** by the author of this ZIP (no network/PostgreSQL there).
>   Run the commands below; if something fails, send the error message and it can be fixed.
> * Nutrition values in `backend/data/foods.csv` are approximate typical values (IFCT / USDA style) entered by hand for 66 common
>   foods. Verify against IFCT 2017 / USDA FoodData Central before presenting them as authoritative, and cite those sources.

## 1. Features
Auth (register/login/JWT/protected routes) · health profile with BMI, BMR, TDEE · AI food image recognition with confidence and manual correction ·
nutrition lookup with adjustable servings · rule-based personalized meal planner (regenerate whole plan or one meal) ·
food diary (add/edit/delete/history) · dashboard with live charts · weekly reports · weight tracking.

## 2. Technology
React 18, Vite, Tailwind CSS 3, React Router 6, Axios, Recharts · Flask 3, Flask-SQLAlchemy, Flask-Migrate, Flask-JWT-Extended, Flask-CORS ·
PostgreSQL · TensorFlow/Keras (MobileNetV2), OpenCV, NumPy, Pandas, scikit-learn.

## 3. Architecture
```
React (5173) --Axios+JWT--> Flask REST API (5000) --SQLAlchemy--> PostgreSQL
                                   |
                                   +--> ml_model/predict.py (loads saved_model/food_model.keras)
```
Photo → `/api/food/predict` → OpenCV resize → MobileNetV2 → top-3 labels → matched by `slug` to `food_items` → nutrition → diary.

## 4. Folder structure
```
frontend/   src/{components,pages,layouts,services,context,utils}
backend/    app.py config.py extensions.py models/ routes/ services/ utils/ data/foods.csv tests/ migrations/
ml_model/   preprocess.py predict.py training/{prepare_dataset,data,train,evaluate}.py dataset/ saved_model/
documentation/  MODULES.md (how each part works, for your viva)
```
(Training scripts live in `ml_model/training/`; the extra copies listed in the brief at `ml_model/train.py` were left out to avoid duplicates.)

## 5. Installation on Windows
Install: **Python 3.10–3.11** (tick "Add to PATH"; TensorFlow 2.16 does not support 3.12+ on some setups, so 3.11 is safest), **Node.js 20 LTS**, **Git**, and **PostgreSQL 16** (or Docker Desktop).
Use **PowerShell**; run each block from the folder named.

### 5.1 PostgreSQL
Option A (Docker, from project root): `docker compose up -d`  → DB `diet_assistant`, user/password `postgres`/`postgres`.
Option B (installed PostgreSQL): open *SQL Shell (psql)* and run `CREATE DATABASE diet_assistant;`

### 5.2 Backend (from `backend/`)
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1          # if blocked: Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
pip install -r requirements.txt
copy .env.example .env              # then edit .env: set DATABASE_URL password and a long JWT_SECRET_KEY
flask --app app db init             # creates migrations/ (only the first time)
flask --app app db migrate -m "initial tables"
flask --app app db upgrade          # creates all tables in PostgreSQL
flask --app app seed-foods          # loads 66 foods from data/foods.csv
python app.py                       # API on http://localhost:5000  (check /api/health)
```
For food recognition also run `pip install -r ..\ml_model\requirements.txt` in the same virtual environment.

### 5.3 Frontend (from `frontend/`)
```powershell
npm install
copy .env.example .env
npm run dev                         # http://localhost:5173
```

## 6. AI model training
**Datasets (free, need a Kaggle account for the second):**
1. Food-101 (international, 101 classes): https://data.vision.ee.ethz.ch/cvl/datasets_extra/food-101/ – extract; images are in `food-101\images\<class>\*.jpg`.
2. Indian Food Images Dataset (80 Indian dishes) on Kaggle: search "Indian Food Images Dataset" by Sourav Banerjee; extract so folders are `<root>\<class>\*.jpg`.

**Organize** (from `ml_model/`, venv active):
```powershell
python training/prepare_dataset.py --food101 "C:\data\food-101\images" --indian "C:\data\indian\Indian Food Images" --per-class 300
```
Tip for a laptop: add `--classes samosa,pizza,hamburger,butter_chicken,...` to use only classes you care about. Class folder names become labels and
**must match the `slug` column of `backend/data/foods.csv`** (e.g. `samosa`, `pizza`, `naan`, `gulab_jamun`) to receive nutrition data. Dishes with no matching slug are still
recognized, but the UI asks the user to search for nutrition manually. Extend `foods.csv` to cover more classes, then re-run `flask --app app seed-foods`.

**Train and evaluate:**
```powershell
python training/train.py --epochs 10 --fine-tune-epochs 10     # slow on CPU; a GPU or Google Colab is much faster
python training/evaluate.py                                    # writes metrics.json, classification_report.csv, confusion_matrix.csv
python predict.py path\to\photo.jpg                            # quick manual test
```
Method: MobileNetV2 (ImageNet weights) frozen → train a new head → fine-tune the last 30 layers at lr 1e-5. 80/20 train/validation split with a fixed seed;
augmentation = flip, rotation, zoom, contrast. Pixel normalization (x/127.5−1) is inside the model, OpenCV only decodes/resizes, so training and serving match.
Limitation to mention in your report: evaluation uses a validation split of the same datasets; real phone photos (mixed dishes, odd lighting) will score lower. Calories cannot be
read from a photo – the app only identifies the dish and uses average per-serving values that the user adjusts.

## 7. Running the app
Start PostgreSQL → backend (`python app.py`) → frontend (`npm run dev`). Register, complete onboarding, then use the pages.

## 8. API documentation
All routes except register/login need `Authorization: Bearer <token>`. Errors are `{"error": "message"}`.

| Method & path | Purpose |
|---|---|
| POST `/api/auth/register` `{full_name,email,password}` | Create user, returns `token` |
| POST `/api/auth/login` `{email,password}` | Returns `token` |
| GET `/api/auth/me` | Current user + metrics |
| GET / PUT `/api/profile` | Read / save health profile (returns BMI, BMR, TDEE, targets) |
| POST `/api/food/predict` (multipart `image`) | Top-3 predictions + matched nutrition; 503 if model missing |
| GET `/api/food/history` | Past recognitions |
| GET `/api/nutrition/food?q=` or `?id=` | Search / fetch foods |
| POST `/api/nutrition/calculate` `{food_id,quantity}` | Nutrition for N servings |
| GET `/api/diary?date=YYYY-MM-DD` | Entries + totals for a day |
| GET `/api/diary/history?days=30` | Daily totals |
| POST `/api/diary` `{food_item_id,meal_type,quantity,entry_date?,recognition_id?}` | Add entry |
| PUT / DELETE `/api/diary/:id` | Edit servings or meal / delete |
| POST `/api/meal-plan/generate` `{meal_type?}` | New plan, or regenerate one meal |
| GET `/api/meal-plan` | Latest plan |
| GET `/api/dashboard/summary` | Targets, today, 7-day series, weight, recent meals |
| GET `/api/reports/weekly` | Last-7-day report (also stored in `weekly_reports`) |

## 9. Formulas
BMI = kg / m². BMR (Mifflin–St Jeor): men 10W+6.25H−5A+5, women …−161, other …−78. TDEE = BMR × activity (1.2 / 1.375 / 1.55 / 1.725 / 1.9).
Target = TDEE −500 (loss) / +400 (gain) / +0 / +300 (muscle), never below 1200 kcal (1500 for men). Protein 1.0–1.8 g/kg by goal, fat 25 % of calories, carbs the rest.
These are **general estimates, not medical advice.**

## 10. Testing
```powershell
cd backend
pytest -v
```
Tests use an in-memory SQLite database (no PostgreSQL needed) and cover registration/login, BMI/BMR/TDEE, nutrition scaling, diary CRUD and user isolation,
dashboard/report numbers, meal-plan diet/allergy filtering, and the prediction endpoint wiring. The prediction tests mock the model output; they verify the API,
not model accuracy (that is `evaluate.py`).

## 11. Deployment
* **Database:** create a hosted PostgreSQL (Render, Neon or Supabase) and copy its connection string into `DATABASE_URL`.
* **Backend (Render Web Service, root `backend/`):** build `pip install -r requirements.txt` (+ `-r ../ml_model/requirements.txt` if the repo root is the build context);
  start `gunicorn app:app --timeout 120`; env vars: `DATABASE_URL`, `JWT_SECRET_KEY`, `CORS_ORIGINS=https://your-frontend.vercel.app`, `ML_MODEL_DIR`.
  After first deploy run `flask --app app db upgrade` and `flask --app app seed-foods` in the Render shell.
* **Model storage:** `food_model.keras` (~10–20 MB) and `class_names.json` must exist in `ml_model/saved_model/` on the server. Either commit them (remove them from `.gitignore`, or use Git LFS) or
  upload to cloud storage and download in the build command. The model loads lazily on the first prediction and stays in memory. TensorFlow needs ≥1–2 GB RAM, so the free tier may be too small;
  use `tensorflow-cpu` to reduce size.
* **Frontend (Vercel/Netlify, root `frontend/`):** build `npm run build`, output `dist`, env `VITE_API_URL=https://your-backend.onrender.com/api`.
  For Netlify add a `_redirects` file in `public/` containing `/* /index.html 200`; Vercel needs a rewrite of all routes to `/index.html`.

## 12. Disclaimers
Estimates only, not medical advice. The meal planner never prescribes medical diets; medical-condition input only excludes some food categories (sweets, fried foods).
