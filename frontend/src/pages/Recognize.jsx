import { useState } from 'react';
import api, { errMsg } from '../services/api';
import FoodPicker from '../components/FoodPicker';
import NutritionCard from '../components/NutritionCard';
import { PageTitle, ErrorBox } from '../components/ui';
import Spinner from '../components/Spinner';
import { cap } from '../utils/format';

export default function Recognize() {
  const [file, setFile] = useState(null); const [preview, setPreview] = useState('');
  const [res, setRes] = useState(null); const [busy, setBusy] = useState(false); const [err, setErr] = useState('');
  const [food, setFood] = useState(null); const [fixing, setFixing] = useState(false);

  const choose = (e) => {
    const f = e.target.files[0]; if (!f) return;
    setFile(f); setPreview(URL.createObjectURL(f)); setRes(null); setFood(null); setErr('');
  };
  const submit = async () => {
    setBusy(true); setErr(''); setRes(null); setFood(null);
    const fd = new FormData(); fd.append('image', file);
    try {
      const { data } = await api.post('/food/predict', fd);
      setRes(data); setFood(data.predictions[0].food);
    } catch (e) { setErr(errMsg(e)); } finally { setBusy(false); }
  };

  return (
    <div>
      <PageTitle title="Food Recognition" sub="Upload a photo. The AI model predicts the dish and you confirm it." />
      <div className="grid gap-6 lg:grid-cols-2">
        <div className="card">
          <label className="grid h-64 cursor-pointer place-items-center overflow-hidden rounded-2xl border-2 border-dashed border-brand-200 bg-brand-50/50 hover:bg-brand-50">
            {preview ? <img src={preview} alt="Food preview" className="h-full w-full object-cover" /> :
              <div className="text-center text-slate-500"><div className="text-4xl">📷</div><p className="mt-2 text-sm font-medium">Click to choose a food photo</p><p className="text-xs">JPG, PNG or WEBP</p></div>}
            <input type="file" accept="image/jpeg,image/png,image/webp" className="hidden" onChange={choose} />
          </label>
          <button className="btn mt-4 w-full" disabled={!file || busy} onClick={submit}>{busy ? 'Analyzing…' : 'Recognize food'}</button>
          {busy && <div className="mt-3"><Spinner label="Running the model…" /></div>}
          <div className="mt-3"><ErrorBox msg={err} /></div>
        </div>
        <div className="space-y-4">
          {res && (
            <div className="card"><h3 className="font-semibold">Model predictions</h3>
              <p className="mb-3 text-xs text-slate-500">Confidence is the model's own probability, not a guarantee. Please verify.</p>
              {res.predictions.map((p, i) => (
                <button key={p.label} onClick={() => setFood(p.food)} disabled={!p.food}
                  className={`mb-2 block w-full rounded-xl border p-3 text-left ${food && p.food && food.id === p.food.id ? 'border-brand-500 bg-brand-50' : 'border-slate-100'} disabled:opacity-60`}>
                  <div className="flex justify-between text-sm font-medium"><span>{cap(p.label)}{i === 0 && ' (top match)'}</span><span>{(p.confidence * 100).toFixed(1)}%</span></div>
                  <div className="mt-1 h-1.5 rounded-full bg-slate-100"><div className="h-1.5 rounded-full bg-brand-500" style={{ width: `${p.confidence * 100}%` }} /></div>
                  {!p.food && <p className="mt-1 text-xs text-amber-600">No nutrition data for this dish yet. Search it below.</p>}
                </button>))}
              <button className="text-sm font-semibold text-brand-700" onClick={() => setFixing(!fixing)}>Wrong food? Correct it manually</button>
              {fixing && <div className="mt-3"><FoodPicker onPick={(f) => { setFood(f); setFixing(false); }} /></div>}
            </div>)}
          {food && <NutritionCard food={food} recognitionId={res?.recognition_id} />}
          {!res && !busy && <div className="card text-sm text-slate-500">Results and nutrition details will appear here.</div>}
        </div>
      </div>
    </div>
  );
}
