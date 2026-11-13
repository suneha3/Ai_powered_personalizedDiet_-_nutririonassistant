import { useState } from 'react';
import api, { errMsg } from '../services/api';
import { ErrorBox } from './ui';

const ACT = [['sedentary', 'Sedentary (little exercise)'], ['light', 'Light (1–3 days/week)'], ['moderate', 'Moderate (3–5 days/week)'], ['active', 'Active (6–7 days/week)'], ['very_active', 'Very active (physical job/2x training)']];
const GOALS = [['weight_loss', 'Weight loss'], ['weight_gain', 'Weight gain'], ['maintenance', 'Weight maintenance'], ['muscle_building', 'Muscle building']];
const DIETS = [['vegetarian', 'Vegetarian'], ['vegan', 'Vegan'], ['eggetarian', 'Eggetarian'], ['non_vegetarian', 'Non-vegetarian']];

export default function ProfileForm({ initial = {}, submitLabel = 'Save', onSaved }) {
  const [f, setF] = useState({ full_name: '', age: '', gender: 'male', height_cm: '', weight_kg: '', activity_level: 'moderate',
    goal: 'maintenance', diet_preference: 'vegetarian', allergies: '', medical_conditions: '', ...initial });
  const [err, setErr] = useState('');
  const [busy, setBusy] = useState(false);
  const set = (k) => (e) => setF({ ...f, [k]: e.target.value });

  const submit = async (e) => {
    e.preventDefault(); setErr(''); setBusy(true);
    try { const { data } = await api.put('/profile', f); onSaved?.(data); }
    catch (x) { setErr(errMsg(x)); } finally { setBusy(false); }
  };
  const Sel = ({ k, opts }) => <select className="input" value={f[k]} onChange={set(k)}>{opts.map(([v, l]) => <option key={v} value={v}>{l}</option>)}</select>;

  return (
    <form onSubmit={submit} className="space-y-4">
      <div className="grid gap-4 sm:grid-cols-2">
        <div className="sm:col-span-2"><label className="label">Full name</label><input className="input" required value={f.full_name} onChange={set('full_name')} /></div>
        <div><label className="label">Age</label><input className="input" type="number" required min="10" max="100" value={f.age} onChange={set('age')} /></div>
        <div><label className="label">Gender</label><Sel k="gender" opts={[['male', 'Male'], ['female', 'Female'], ['other', 'Other']]} /></div>
        <div><label className="label">Height (cm)</label><input className="input" type="number" required min="100" max="250" step="0.1" value={f.height_cm} onChange={set('height_cm')} /></div>
        <div><label className="label">Weight (kg)</label><input className="input" type="number" required min="25" max="300" step="0.1" value={f.weight_kg} onChange={set('weight_kg')} /></div>
        <div><label className="label">Activity level</label><Sel k="activity_level" opts={ACT} /></div>
        <div><label className="label">Fitness goal</label><Sel k="goal" opts={GOALS} /></div>
        <div className="sm:col-span-2"><label className="label">Dietary preference</label><Sel k="diet_preference" opts={DIETS} /></div>
        <div className="sm:col-span-2"><label className="label">Food allergies (comma separated)</label>
          <input className="input" placeholder="e.g. nuts, dairy, gluten, egg, fish, soy" value={f.allergies} onChange={set('allergies')} /></div>
        <div className="sm:col-span-2"><label className="label">Medical conditions (optional)</label>
          <input className="input" placeholder="e.g. diabetes, high blood pressure" value={f.medical_conditions} onChange={set('medical_conditions')} />
          <p className="mt-1 text-xs text-slate-400">Used only to avoid some foods (e.g. sweets). It does not create a medical diet. Please consult a doctor or dietitian.</p></div>
      </div>
      <ErrorBox msg={err} />
      <button className="btn w-full" disabled={busy}>{busy ? 'Saving…' : submitLabel}</button>
    </form>
  );
}
