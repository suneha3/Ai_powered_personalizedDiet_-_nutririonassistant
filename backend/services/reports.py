from datetime import date, timedelta
from sqlalchemy import func
from extensions import db
from models import FoodDiary, WeightLog, WeeklyReport, FoodItem
from utils.calc import health_metrics


def daily_totals(user_id, start, end):
    rows = (db.session.query(FoodDiary.entry_date, func.sum(FoodDiary.calories), func.sum(FoodDiary.protein),
                             func.sum(FoodDiary.carbs), func.sum(FoodDiary.fat))
            .filter(FoodDiary.user_id == user_id, FoodDiary.entry_date.between(start, end))
            .group_by(FoodDiary.entry_date).all())
    by_day = {r[0]: r for r in rows}
    out, d = [], start
    while d <= end:
        r = by_day.get(d)
        out.append({"date": d.isoformat(),
                    "calories": round(r[1], 1) if r else 0, "protein": round(r[2], 1) if r else 0,
                    "carbs": round(r[3], 1) if r else 0, "fat": round(r[4], 1) if r else 0})
        d += timedelta(days=1)
    return out


def weight_series(user_id, start, end):
    logs = (WeightLog.query.filter(WeightLog.user_id == user_id, WeightLog.log_date.between(start, end))
            .order_by(WeightLog.log_date, WeightLog.id).all())
    return [{"date": l.log_date.isoformat(), "weight": l.weight_kg} for l in logs]


def weight_change(user_id, start, end):
    """Last weight in the period minus the last weight before it (or first in period)."""
    in_period = weight_series(user_id, start, end)
    if not in_period:
        return None
    before = (WeightLog.query.filter(WeightLog.user_id == user_id, WeightLog.log_date < start)
              .order_by(WeightLog.log_date.desc(), WeightLog.id.desc()).first())
    base = before.weight_kg if before else in_period[0]["weight"]
    return round(in_period[-1]["weight"] - base, 1)


def goal_progress(profile, avg_cal, change):
    target = health_metrics(profile)["target_calories"]
    if avg_cal == 0:
        return "No food logged this week yet. Log meals to see progress."
    diff = round(avg_cal - target)
    msg = f"Average intake was {round(avg_cal)} kcal against a target of {target} kcal ({diff:+d})."
    if change is not None:
        msg += f" Weight change this week: {change:+.1f} kg."
    return msg


def build_weekly(user, end=None, save=True):
    end = end or date.today()
    start = end - timedelta(days=6)
    days = daily_totals(user.id, start, end)
    logged = [d for d in days if d["calories"] > 0]
    n = len(logged) or 1
    top = (db.session.query(FoodItem.name, func.count(FoodDiary.id))
           .join(FoodDiary, FoodDiary.food_item_id == FoodItem.id)
           .filter(FoodDiary.user_id == user.id, FoodDiary.entry_date.between(start, end))
           .group_by(FoodItem.name).order_by(func.count(FoodDiary.id).desc()).limit(5).all())
    change = weight_change(user.id, start, end)
    avg = lambda k: round(sum(d[k] for d in days) / n, 1)
    summary = {
        "week_start": start.isoformat(), "week_end": end.isoformat(), "days": days, "days_logged": len(logged),
        "total_calories": round(sum(d["calories"] for d in days)),
        "avg_calories": round(avg("calories")), "avg_protein": avg("protein"),
        "avg_carbs": avg("carbs"), "avg_fat": avg("fat"),
        "top_foods": [{"name": a, "count": b} for a, b in top],
        "weights": weight_series(user.id, start, end), "weight_change": change,
        "goal_progress": goal_progress(user.profile, avg("calories") if logged else 0, change),
    }
    if save:
        rep = WeeklyReport.query.filter_by(user_id=user.id, week_end=end).first()
        if rep:
            rep.summary = summary
        else:
            db.session.add(WeeklyReport(user_id=user.id, week_start=start, week_end=end, summary=summary))
        db.session.commit()
    return summary
