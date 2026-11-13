import { useEffect, useState } from 'react';
import api, { errMsg } from '../services/api';
import Spinner from '../components/Spinner';
import { PageTitle, Empty, ErrorBox, Disclaimer } from '../components/ui';
import { MEALS, cap } from '../utils/format';

export default function MealPlanner() {
  const [plan, setPlan] = useState(undefined); const [busy, setBusy] = useState(''); const [err, setErr] = useState(''); const [msg, setMsg] = useState('');
  useEffect(() => { api.get('/meal-plan').then((r) => setPlan(r.data)).catch((e) => { setErr(errMsg(e)); setPlan(null); }); }, []);

  const generate = async (meal) => {
    setBusy(meal || 'all'); setErr(''); setMsg('');
    try { setPlan((await api.post('/meal-plan/generate', meal ? { meal_type: meal } : {})).data); }
    catch (e) { setErr(errMsg(e)); } finally { setBusy(''); }
  };
  const log = async (it, meal) => {
    try { await api.post('/diary', { food_item_id: it.food_item_id, meal_type: meal, quantity: it.quantity }); setMsg(`${it.name} added to today's diary ✓`); }
    catch (e) { setErr(errMsg(e)); }
  };
  if (plan === undefined) return <Spinner label="Loading meal plan…" />;
  return (
    <div>
      <PageTitle title="Personalized Meal Planner" sub="Built from your calorie target, goal, diet preference and allergies.">
        <button className="btn" disabled={!!busy} onClick={() => generate()}>{busy === 'all' ? 'Generating…' : plan ? 'Regenerate full plan' : 'Generate my plan'}</button>
      </PageTitle>
      <ErrorBox msg={err} />{msg && <p className="mb-3 text-sm font-medium text-brand-700">{msg}</p>}
      {!plan ? <Empty title="No meal plan yet" text="Generate a plan tailored to your profile." /> : (
        <>
          <p className="mb-4 text-sm text-slate-600">Target <b>{plan.target_calories} kcal</b> · Planned <b>{plan.planned_calories} kcal</b></p>
          <div className="grid gap-4 md:grid-cols-2">
            {MEALS.map((meal) => (
              <div key={meal} className="card">
                <div className="mb-3 flex items-center justify-between"><h3 className="font-semibold">{cap(meal)}</h3>
                  <button className="text-xs font-semibold text-brand-700" disabled={!!busy} onClick={() => generate(meal)}>{busy === meal ? '…' : '↻ Regenerate'}</button></div>
                {plan.meals[meal].length === 0 && <p className="text-sm text-slate-500">No matching foods for your preferences.</p>}
                {plan.meals[meal].map((it) => (
                  <div key={it.id} className="mb-2 rounded-xl bg-slate-50 p-3 text-sm">
                    <div className="flex justify-between"><span className="font-medium">{it.name}</span><span>{Math.round(it.calories)} kcal</span></div>
                    <p className="text-xs text-slate-500">{it.quantity} × {it.serving_desc} · P {it.protein}g · C {it.carbs}g · F {it.fat}g</p>
                    <button className="mt-1 text-xs font-semibold text-brand-700" onClick={() => log(it, meal)}>+ Log this meal</button>
                  </div>))}
              </div>))}
          </div>
          <div className="mt-6"><Disclaimer /></div>
        </>)}
    </div>
  );
}
