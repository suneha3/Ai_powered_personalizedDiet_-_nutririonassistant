import { useEffect, useState } from 'react';
import { PieChart, Pie, Cell, Tooltip } from 'recharts';
import api, { errMsg } from '../services/api';
import { MEALS, cap, round } from '../utils/format';
import { ErrorBox, Disclaimer } from './ui';

const COLORS = ['#4caf6e', '#f2b84b', '#e07a5f'];

// Shows nutrition for a food, lets the user change servings and save to the diary
export default function NutritionCard({ food, recognitionId, defaultMeal = 'lunch', onSaved }) {
  const [qty, setQty] = useState(1);
  const [meal, setMeal] = useState(defaultMeal);
  const [n, setN] = useState(null);
  const [err, setErr] = useState('');
  const [msg, setMsg] = useState('');

  useEffect(() => { setQty(1); setMsg(''); }, [food.id]);
  useEffect(() => {
    const q = parseFloat(qty);
    if (!q || q <= 0) return;
    api.post('/nutrition/calculate', { food_id: food.id, quantity: q })
      .then((r) => { setN(r.data.nutrition); setErr(''); })
      .catch((e) => setErr(errMsg(e)));
  }, [food.id, qty]);

  const save = async () => {
    try {
      await api.post('/diary', { food_item_id: food.id, meal_type: meal, quantity: parseFloat(qty), recognition_id: recognitionId });
      setMsg('Saved to your food diary ✓'); setErr(''); onSaved?.();
    } catch (e) { setErr(errMsg(e)); }
  };

  const pie = n ? [{ name: 'Protein', value: n.protein * 4 }, { name: 'Carbs', value: n.carbs * 4 }, { name: 'Fat', value: n.fat * 9 }] : [];
  return (
    <div className="card">
      <div className="flex items-start justify-between gap-3">
        <div><h3 className="text-lg font-bold">{food.name}</h3>
          <p className="text-xs text-slate-500">1 serving = {food.serving_desc} (~{food.serving_g} g) · {food.cuisine}</p></div>
        <span className="rounded-full bg-brand-50 px-2.5 py-1 text-xs font-medium text-brand-700">{food.source ? 'Reference data' : ''}</span>
      </div>
      <div className="mt-4 grid gap-4 sm:grid-cols-[1fr_auto]">
        <div>
          <div className="grid grid-cols-5 gap-2 text-center">
            {[['Calories', n?.calories, 'kcal'], ['Protein', n?.protein, 'g'], ['Carbs', n?.carbs, 'g'], ['Fat', n?.fat, 'g'], ['Fibre', n?.fibre, 'g']].map(([l, v, u]) => (
              <div key={l} className="rounded-xl bg-slate-50 p-2"><p className="text-[10px] font-semibold uppercase text-slate-400">{l}</p>
                <p className="text-base font-bold">{round(v, l === 'Calories' ? 0 : 1)}</p><p className="text-[10px] text-slate-400">{u}</p></div>
            ))}
          </div>
          <div className="mt-4 grid gap-3 sm:grid-cols-2">
            <div><label className="label">Servings</label>
              <input className="input" type="number" min="0.1" step="0.5" value={qty} onChange={(e) => setQty(e.target.value)} />
              {n && <p className="mt-1 text-xs text-slate-400">≈ {n.total_grams} g total</p>}</div>
            <div><label className="label">Meal</label>
              <select className="input" value={meal} onChange={(e) => setMeal(e.target.value)}>{MEALS.map((m) => <option key={m} value={m}>{cap(m)}</option>)}</select></div>
          </div>
        </div>
        {n && <PieChart width={120} height={120}><Pie data={pie} dataKey="value" innerRadius={30} outerRadius={55}>{pie.map((_, i) => <Cell key={i} fill={COLORS[i]} />)}</Pie><Tooltip formatter={(v) => `${Math.round(v)} kcal`} /></PieChart>}
      </div>
      <div className="mt-4 space-y-2"><ErrorBox msg={err} />{msg && <p className="text-sm font-medium text-brand-700">{msg}</p>}
        <button className="btn w-full" onClick={save}>Add to food diary</button><Disclaimer /></div>
    </div>
  );
}
