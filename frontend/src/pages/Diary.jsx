import { useCallback, useEffect, useState } from 'react';
import api, { errMsg } from '../services/api';
import FoodPicker from '../components/FoodPicker';
import Spinner from '../components/Spinner';
import { PageTitle, ErrorBox, Empty } from '../components/ui';
import { MEALS, cap, today } from '../utils/format';

export default function Diary() {
  const [date, setDate] = useState(today());
  const [data, setData] = useState(null); const [hist, setHist] = useState([]); const [err, setErr] = useState('');
  const [adding, setAdding] = useState(null); // {meal, food, qty}

  const load = useCallback(async () => {
    try {
      setData((await api.get('/diary', { params: { date } })).data);
      setHist((await api.get('/diary/history', { params: { days: 30 } })).data);
    } catch (e) { setErr(errMsg(e)); }
  }, [date]);
  useEffect(() => { load(); }, [load]);

  const add = async () => {
    try { await api.post('/diary', { food_item_id: adding.food.id, meal_type: adding.meal, quantity: parseFloat(adding.qty), entry_date: date }); setAdding(null); load(); }
    catch (e) { setErr(errMsg(e)); }
  };
  const edit = async (e) => {
    const v = window.prompt(`Servings of ${e.food_name}:`, e.quantity);
    if (v === null) return;
    try { await api.put(`/diary/${e.id}`, { quantity: parseFloat(v) }); load(); } catch (x) { setErr(errMsg(x)); }
  };
  const del = async (e) => { if (window.confirm('Delete this entry?')) { try { await api.delete(`/diary/${e.id}`); load(); } catch (x) { setErr(errMsg(x)); } } };

  if (!data) return <Spinner label="Loading diary…" />;
  const t = data.totals;
  return (
    <div>
      <PageTitle title="Daily Food Diary" sub="Add, edit and review what you eat.">
        <input type="date" className="input w-auto" value={date} max={today()} onChange={(e) => setDate(e.target.value)} />
      </PageTitle>
      <ErrorBox msg={err} />
      <div className="mb-4 grid grid-cols-2 gap-3 sm:grid-cols-5">
        {[['Calories', t.calories, 'kcal'], ['Protein', t.protein, 'g'], ['Carbs', t.carbs, 'g'], ['Fat', t.fat, 'g'], ['Fibre', t.fibre, 'g']].map(([l, v, u]) => (
          <div key={l} className="card !p-3 text-center"><p className="label !mb-0">{l}</p><p className="text-xl font-bold">{Math.round(v)}<span className="text-xs text-slate-400"> {u}</span></p></div>))}
      </div>
      <div className="grid gap-4 lg:grid-cols-3">
        <div className="space-y-4 lg:col-span-2">
          {MEALS.map((meal) => {
            const items = data.entries.filter((e) => e.meal_type === meal);
            return (
              <div key={meal} className="card">
                <div className="mb-2 flex items-center justify-between"><h3 className="font-semibold">{cap(meal)}</h3>
                  <button className="text-xs font-semibold text-brand-700" onClick={() => setAdding({ meal, food: null, qty: 1 })}>+ Add food</button></div>
                {items.length === 0 ? <p className="text-sm text-slate-400">Nothing logged.</p> : items.map((e) => (
                  <div key={e.id} className="flex items-center justify-between border-t border-slate-50 py-2 text-sm">
                    <div><p className="font-medium">{e.food_name}</p><p className="text-xs text-slate-500">{e.quantity} × {e.serving_desc} · P {e.protein}g · C {e.carbs}g · F {e.fat}g</p></div>
                    <div className="flex items-center gap-3"><span className="font-semibold">{Math.round(e.calories)} kcal</span>
                      <button className="text-xs text-brand-700" onClick={() => edit(e)}>Edit</button><button className="text-xs text-red-500" onClick={() => del(e)}>Delete</button></div>
                  </div>))}
              </div>);
          })}
          {adding && (
            <div className="card border-brand-200">
              <h3 className="mb-3 font-semibold">Add to {cap(adding.meal)}</h3>
              {!adding.food ? <FoodPicker onPick={(food) => setAdding({ ...adding, food })} /> : (
                <div className="flex flex-wrap items-end gap-3"><p className="font-medium">{adding.food.name}</p>
                  <div><label className="label">Servings</label><input className="input w-28" type="number" min="0.1" step="0.5" value={adding.qty} onChange={(e) => setAdding({ ...adding, qty: e.target.value })} /></div>
                  <button className="btn" onClick={add}>Save</button></div>)}
              <button className="mt-3 text-xs text-slate-500" onClick={() => setAdding(null)}>Cancel</button>
            </div>)}
        </div>
        <div className="card h-fit"><h3 className="mb-2 font-semibold">History (last 30 days)</h3>
          {hist.length === 0 ? <Empty title="No history yet" text="Days you log meals appear here." /> :
            hist.map((h) => (<button key={h.date} onClick={() => setDate(h.date)} className={`flex w-full justify-between rounded-lg px-2 py-1.5 text-sm hover:bg-brand-50 ${h.date === date ? 'bg-brand-50' : ''}`}><span>{h.date}</span><span className="text-slate-500">{Math.round(h.calories)} kcal</span></button>))}
        </div>
      </div>
    </div>
  );
}
