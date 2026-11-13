import { useEffect, useState } from 'react';
import api from '../services/api';

// Search the nutrition database and pick a food
export default function FoodPicker({ onPick, placeholder = 'Search food (e.g. paneer, idli, pizza)…' }) {
  const [q, setQ] = useState('');
  const [results, setResults] = useState([]);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    const t = setTimeout(async () => {
      setBusy(true);
      try { setResults((await api.get('/nutrition/food', { params: { q } })).data); }
      catch { setResults([]); }
      finally { setBusy(false); }
    }, 250);
    return () => clearTimeout(t);
  }, [q]);

  return (
    <div>
      <input className="input" value={q} onChange={(e) => setQ(e.target.value)} placeholder={placeholder} />
      <div className="mt-2 max-h-64 overflow-y-auto rounded-xl border border-slate-100">
        {busy && <p className="p-3 text-xs text-slate-400">Searching…</p>}
        {!busy && results.length === 0 && <p className="p-3 text-sm text-slate-500">No foods found.</p>}
        {results.map((f) => (
          <button key={f.id} onClick={() => onPick(f)} className="flex w-full items-center justify-between border-b border-slate-50 px-3 py-2 text-left text-sm last:border-0 hover:bg-brand-50">
            <span>{f.name} <span className="text-xs text-slate-400">· {f.serving_desc}</span></span>
            <span className="text-xs text-slate-500">{Math.round(f.calories)} kcal</span>
          </button>
        ))}
      </div>
    </div>
  );
}
