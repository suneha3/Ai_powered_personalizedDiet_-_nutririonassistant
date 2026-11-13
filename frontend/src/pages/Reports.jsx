import { useEffect, useState } from 'react';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid, PieChart, Pie, Cell, LineChart, Line } from 'recharts';
import api, { errMsg } from '../services/api';
import Spinner from '../components/Spinner';
import { PageTitle, Stat, ErrorBox, Empty, Disclaimer } from '../components/ui';
import { shortDay } from '../utils/format';

export default function Reports() {
  const [r, setR] = useState(null); const [err, setErr] = useState('');
  useEffect(() => { api.get('/reports/weekly').then((x) => setR(x.data)).catch((e) => setErr(errMsg(e))); }, []);
  if (err) return <ErrorBox msg={err} />;
  if (!r) return <Spinner label="Building your weekly report…" />;
  const days = r.days.map((d) => ({ ...d, day: shortDay(d.date) }));
  const macro = [{ name: 'Protein', value: r.avg_protein * 4 }, { name: 'Carbs', value: r.avg_carbs * 4 }, { name: 'Fat', value: r.avg_fat * 9 }];
  return (
    <div>
      <PageTitle title="Weekly Progress Report" sub={`${r.week_start} to ${r.week_end} · ${r.days_logged} of 7 days logged`} />
      {r.days_logged === 0 && <div className="mb-6"><Empty title="No data for this week" text="Log meals in your food diary and your report will fill in automatically." /></div>}
      <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
        <Stat label="Total calories" value={r.total_calories} unit="kcal" />
        <Stat label="Avg daily calories" value={r.avg_calories} unit="kcal" hint="On days with logs" />
        <Stat label="Avg protein" value={r.avg_protein} unit="g" />
        <Stat label="Weight change" value={r.weight_change == null ? '-' : `${r.weight_change > 0 ? '+' : ''}${r.weight_change}`} unit="kg" />
      </div>
      <div className="card mt-6"><h3 className="font-semibold">Goal progress</h3><p className="mt-1 text-sm text-slate-600">{r.goal_progress}</p></div>
      <div className="mt-6 grid gap-4 lg:grid-cols-3">
        <div className="card lg:col-span-2"><h3 className="mb-2 font-semibold">Daily calories & protein</h3>
          <ResponsiveContainer width="100%" height={240}><BarChart data={days}><CartesianGrid strokeDasharray="3 3" vertical={false} /><XAxis dataKey="day" /><YAxis /><Tooltip />
            <Bar dataKey="calories" fill="#4caf6e" radius={[6, 6, 0, 0]} /><Bar dataKey="protein" fill="#f2b84b" radius={[6, 6, 0, 0]} /></BarChart></ResponsiveContainer></div>
        <div className="card"><h3 className="mb-2 font-semibold">Average macro split (by calories)</h3>
          <ResponsiveContainer width="100%" height={200}><PieChart><Pie data={macro} dataKey="value" nameKey="name" outerRadius={75} label={({ name }) => name}>{['#4caf6e', '#f2b84b', '#e07a5f'].map((c) => <Cell key={c} fill={c} />)}</Pie><Tooltip formatter={(v) => `${Math.round(v)} kcal`} /></PieChart></ResponsiveContainer>
          <p className="text-xs text-slate-500">Carbs {r.avg_carbs} g · Fat {r.avg_fat} g (daily average)</p></div>
        <div className="card"><h3 className="mb-2 font-semibold">Most frequent foods</h3>
          {r.top_foods.length === 0 ? <p className="text-sm text-slate-500">No foods logged.</p> : r.top_foods.map((f) => <div key={f.name} className="flex justify-between border-t border-slate-50 py-1.5 text-sm"><span>{f.name}</span><span className="text-slate-500">{f.count}×</span></div>)}</div>
        <div className="card lg:col-span-2"><h3 className="mb-2 font-semibold">Weight this week</h3>
          {r.weights.length < 2 ? <p className="text-sm text-slate-500">Log weight updates from your Profile to see a weekly trend.</p> :
            <ResponsiveContainer width="100%" height={180}><LineChart data={r.weights}><XAxis dataKey="date" /><YAxis domain={['dataMin - 1', 'dataMax + 1']} /><Tooltip /><Line dataKey="weight" stroke="#2f7848" strokeWidth={2} /></LineChart></ResponsiveContainer>}</div>
      </div>
      <div className="mt-6"><Disclaimer /></div>
    </div>
  );
}
