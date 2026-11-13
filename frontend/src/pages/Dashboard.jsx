
import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  ReferenceLine,
  LineChart,
  Line,
  CartesianGrid,
} from 'recharts';

import api, { errMsg } from '../services/api';
import Spinner from '../components/Spinner';
import { ErrorBox, Disclaimer } from '../components/ui';
import { shortDay, cap } from '../utils/format';

function StatCard({ label, value, unit, note, icon, color }) {
  return (
    <div className="group rounded-2xl border border-slate-100 bg-white p-5 shadow-sm transition-all duration-300 hover:-translate-y-1 hover:shadow-lg">
      <div className="flex items-start justify-between">
        <div>
          <p className="text-sm font-medium text-slate-500">{label}</p>
          <div className="mt-3 flex items-baseline gap-2">
            <span className="text-3xl font-bold tracking-tight text-slate-900">
              {value ?? 0}
            </span>
            <span className="text-sm font-medium text-slate-400">{unit}</span>
          </div>
        </div>
        <div className={`flex h-11 w-11 items-center justify-center rounded-xl text-xl ${color}`}>
          {icon}
        </div>
      </div>
      <p className="mt-3 text-xs text-slate-500">{note}</p>
    </div>
  );
}

function MacroProgress({ label, value, target, color, unit = 'g' }) {
  const percentage = target > 0
    ? Math.min((value / target) * 100, 100)
    : 0;

  return (
    <div>
      <div className="mb-2 flex items-center justify-between">
        <span className="text-sm font-medium text-slate-700">{label}</span>
        <span className="text-sm font-semibold text-slate-800">
          {Math.round(value || 0)} / {Math.round(target || 0)} {unit}
        </span>
      </div>
      <div className="h-2.5 overflow-hidden rounded-full bg-slate-100">
        <div
          className={`h-full rounded-full transition-all duration-700 ${color}`}
          style={{ width: `${percentage}%` }}
        />
      </div>
    </div>
  );
}

function ChartTooltip({ active, payload, label }) {
  if (!active || !payload?.length) return null;

  return (
    <div className="rounded-xl border border-slate-100 bg-white px-4 py-3 shadow-xl">
      <p className="mb-1 text-xs font-medium text-slate-500">{label}</p>
      {payload.map((item, index) => (
        <p key={index} className="text-sm font-bold text-slate-800">
          {Math.round(item.value)} {item.name === 'calories' ? 'kcal' : 'g'}
        </p>
      ))}
    </div>
  );
}

export default function Dashboard() {
  const [d, setD] = useState(null);
  const [err, setErr] = useState('');

  useEffect(() => {
    api.get('/dashboard/summary')
      .then((response) => setD(response.data))
      .catch((error) => setErr(errMsg(error)));
  }, []);

  if (err) return <ErrorBox msg={err} />;
  if (!d) return <Spinner label="Preparing your nutrition dashboard..." />;

  const { metrics: m, today: t } = d;
  const week = d.week || [];
  const weight = d.weight || [];
  const recentMeals = d.recent_meals || [];

  const chart = week.map((item) => ({
    ...item,
    day: shortDay(item.date),
  }));

  return (
    <div className="min-h-screen space-y-7 bg-[#f8faf8] pb-8">

      {/* Header */}
      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
        <div>
          <p className="mb-2 text-xs font-bold uppercase tracking-[0.2em] text-emerald-700">
            Your wellness overview
          </p>
          <h1 className="text-3xl font-bold tracking-tight text-slate-900">
            Good day! 👋
          </h1>
          <p className="mt-2 text-sm text-slate-500">
            Here's how your nutrition journey is going today.
          </p>
        </div>

        <div className="flex flex-wrap gap-3">
          <Link
            to="/recognize"
            className="inline-flex items-center justify-center gap-2 rounded-xl bg-emerald-700 px-5 py-3 text-sm font-semibold text-white shadow-lg shadow-emerald-900/10 transition hover:bg-emerald-800"
          >
            <span>✦</span> Recognize food
          </Link>
          <Link
            to="/food-diary"
            className="inline-flex items-center justify-center rounded-xl border border-slate-200 bg-white px-5 py-3 text-sm font-semibold text-slate-700 transition hover:bg-slate-50"
          >
            + Add meal
          </Link>
        </div>
      </div>

      {/* Welcome banner */}
      <div className="relative overflow-hidden rounded-3xl bg-gradient-to-r from-emerald-900 via-emerald-800 to-teal-700 p-6 text-white shadow-lg sm:p-8">
        <div className="relative z-10 max-w-xl">
          <p className="text-sm font-medium text-emerald-100">
            YOUR DAILY NUTRITION GOAL
          </p>
          <h2 className="mt-3 text-3xl font-bold sm:text-4xl">
            Small steps. Healthier you.
          </h2>
          <p className="mt-3 max-w-md text-sm leading-6 text-emerald-100">
            Stay consistent with your meals, track your nutrition, and make
            every bite count.
          </p>
          <Link
            to="/meal-planner"
            className="mt-6 inline-flex rounded-xl bg-white px-5 py-3 text-sm font-bold text-emerald-900 transition hover:bg-emerald-50"
          >
            Explore meal plans →
          </Link>
        </div>
        <div className="pointer-events-none absolute -right-10 -top-20 h-72 w-72 rounded-full border-[35px] border-white/10" />
        <div className="pointer-events-none absolute -bottom-32 right-36 h-64 w-64 rounded-full bg-white/5" />
        <div className="pointer-events-none absolute right-10 top-7 hidden text-7xl opacity-80 sm:block">
          🥗
        </div>
      </div>

      {/* Stats */}
      <section>
        <div className="mb-4 flex items-center justify-between">
          <h2 className="text-lg font-bold text-slate-900">
            Today's overview
          </h2>
          <span className="rounded-full bg-emerald-50 px-3 py-1 text-xs font-semibold text-emerald-700">
            Live nutrition stats
          </span>
        </div>

        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
          <StatCard
            label="Daily calorie target"
            value={Math.round(m.target_calories)}
            unit="kcal"
            note={`BMI ${m.bmi} · ${m.bmi_category}`}
            icon="🎯"
            color="bg-emerald-50"
          />
          <StatCard
            label="Calories consumed"
            value={Math.round(t.calories)}
            unit="kcal"
            note="Total food logged today"
            icon="🍎"
            color="bg-orange-50"
          />
          <StatCard
            label="Calories remaining"
            value={Math.round(t.remaining)}
            unit="kcal"
            note={t.remaining < 0 ? 'Daily target exceeded' : 'Available for today'}
            icon="⚡"
            color="bg-blue-50"
          />
          <StatCard
            label="Protein consumed"
            value={Math.round(t.protein)}
            unit="g"
            note={`Daily target: ${m.macro_targets.protein} g`}
            icon="💪"
            color="bg-purple-50"
          />
        </div>
      </section>

      {/* Main nutrition area */}
      <div className="grid grid-cols-1 gap-5 xl:grid-cols-3">

        {/* Macro breakdown */}
        <section className="rounded-2xl border border-slate-100 bg-white p-6 shadow-sm">
          <div className="mb-6">
            <h2 className="text-lg font-bold text-slate-900">
              Nutrition breakdown
            </h2>
            <p className="mt-1 text-sm text-slate-500">
              Your daily macronutrient progress
            </p>
          </div>

          <div className="space-y-6">
            <MacroProgress
              label="Calories"
              value={t.calories}
              target={m.target_calories}
              color="bg-emerald-500"
              unit="kcal"
            />
            <MacroProgress
              label="Protein"
              value={t.protein}
              target={m.macro_targets.protein}
              color="bg-blue-500"
            />
            <MacroProgress
              label="Carbohydrates"
              value={t.carbs}
              target={m.macro_targets.carbs}
              color="bg-orange-400"
            />
            <MacroProgress
              label="Fat"
              value={t.fat}
              target={m.macro_targets.fat}
              color="bg-purple-500"
            />
          </div>

          <div className="mt-7 rounded-xl bg-emerald-50 p-4">
            <p className="text-sm font-semibold text-emerald-900">
              Keep going! 🌱
            </p>
            <p className="mt-1 text-xs leading-5 text-emerald-700">
              Consistent meal tracking helps you understand your eating habits.
            </p>
          </div>
        </section>

        {/* Weekly calories */}
        <section className="rounded-2xl border border-slate-100 bg-white p-6 shadow-sm xl:col-span-2">
          <div className="mb-5 flex flex-wrap items-center justify-between gap-3">
            <div>
              <h2 className="text-lg font-bold text-slate-900">
                Weekly calorie intake
              </h2>
              <p className="mt-1 text-sm text-slate-500">
                Your daily calorie consumption
              </p>
            </div>
            <span className="rounded-lg bg-emerald-50 px-3 py-2 text-xs font-semibold text-emerald-700">
              Last 7 days
            </span>
          </div>

          <ResponsiveContainer width="100%" height={270}>
            <BarChart data={chart} barSize={30}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#edf1ed" />
              <XAxis
                dataKey="day"
                axisLine={false}
                tickLine={false}
                tick={{ fill: '#94a3b8', fontSize: 12 }}
                dy={10}
              />
              <YAxis
                axisLine={false}
                tickLine={false}
                tick={{ fill: '#94a3b8', fontSize: 12 }}
              />
              <Tooltip content={<ChartTooltip />} />
              <ReferenceLine
                y={m.target_calories}
                stroke="#f59e0b"
                strokeDasharray="5 5"
              />
              <Bar
                dataKey="calories"
                name="calories"
                fill="#16a36a"
                radius={[7, 7, 0, 0]}
              />
            </BarChart>
          </ResponsiveContainer>
        </section>

        {/* Weekly protein */}
        <section className="rounded-2xl border border-slate-100 bg-white p-6 shadow-sm xl:col-span-2">
          <h2 className="text-lg font-bold text-slate-900">
            Weekly protein intake
          </h2>
          <p className="mb-5 mt-1 text-sm text-slate-500">
            Monitor your protein consumption over the week
          </p>

          <ResponsiveContainer width="100%" height={230}>
            <BarChart data={chart} barSize={30}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#edf1ed" />
              <XAxis
                dataKey="day"
                axisLine={false}
                tickLine={false}
                tick={{ fill: '#94a3b8', fontSize: 12 }}
                dy={10}
              />
              <YAxis
                axisLine={false}
                tickLine={false}
                tick={{ fill: '#94a3b8', fontSize: 12 }}
              />
              <Tooltip content={<ChartTooltip />} />
              <ReferenceLine
                y={m.macro_targets.protein}
                stroke="#f59e0b"
                strokeDasharray="5 5"
              />
              <Bar
                dataKey="protein"
                name="protein"
                fill="#e8a83c"
                radius={[7, 7, 0, 0]}
              />
            </BarChart>
          </ResponsiveContainer>
        </section>

        {/* Weight progress */}
        <section className="rounded-2xl border border-slate-100 bg-white p-6 shadow-sm">
          <h2 className="text-lg font-bold text-slate-900">
            Weight progress
          </h2>
          <p className="mb-5 mt-1 text-sm text-slate-500">
            Track your progress over time
          </p>

          {weight.length < 2 ? (
            <div className="flex min-h-[190px] flex-col items-center justify-center rounded-2xl bg-slate-50 p-5 text-center">
              <span className="text-4xl">⚖️</span>
              <p className="mt-3 text-sm font-semibold text-slate-700">
                {weight[0]?.weight ?? '-'} kg
              </p>
              <p className="mt-1 text-xs text-slate-500">
                Add more weight entries to see your progress chart.
              </p>
              <Link
                to="/profile"
                className="mt-4 text-sm font-semibold text-emerald-700 hover:underline"
              >
                Update profile →
              </Link>
            </div>
          ) : (
            <ResponsiveContainer width="100%" height={210}>
              <LineChart data={weight}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#edf1ed" />
                <XAxis
                  dataKey="date"
                  tick={{ fontSize: 10, fill: '#94a3b8' }}
                  axisLine={false}
                  tickLine={false}
                />
                <YAxis
                  domain={['dataMin - 1', 'dataMax + 1']}
                  axisLine={false}
                  tickLine={false}
                />
                <Tooltip />
                <Line
                  dataKey="weight"
                  stroke="#15976a"
                  strokeWidth={3}
                  dot={{ r: 4, fill: '#15976a' }}
                  activeDot={{ r: 7 }}
                />
              </LineChart>
            </ResponsiveContainer>
          )}
        </section>
      </div>

      {/* Recent meals */}
      <section className="overflow-hidden rounded-2xl border border-slate-100 bg-white shadow-sm">
        <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 p-6">
          <div>
            <h2 className="text-lg font-bold text-slate-900">
              Recent meals
            </h2>
            <p className="mt-1 text-sm text-slate-500">
              Your latest food diary entries
            </p>
          </div>
          <Link
            to="/food-diary"
            className="rounded-xl bg-emerald-50 px-4 py-2 text-sm font-semibold text-emerald-700 transition hover:bg-emerald-100"
          >
            View food diary →
          </Link>
        </div>

        {recentMeals.length === 0 ? (
          <div className="p-10 text-center">
            <div className="text-4xl">🍽️</div>
            <h3 className="mt-3 font-semibold text-slate-800">
              No meals recorded yet
            </h3>
            <p className="mt-1 text-sm text-slate-500">
              Start tracking your meals to see your nutrition history here.
            </p>
            <Link
              to="/recognize"
              className="mt-5 inline-flex rounded-xl bg-emerald-700 px-5 py-3 text-sm font-semibold text-white hover:bg-emerald-800"
            >
              Recognize a food
            </Link>
          </div>
        ) : (
          <div className="divide-y divide-slate-100">
            {recentMeals.map((meal) => (
              <div
                key={meal.id}
                className="flex flex-wrap items-center justify-between gap-4 px-6 py-4 transition hover:bg-slate-50"
              >
                <div className="flex items-center gap-4">
                  <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-emerald-50 text-xl">
                    🥗
                  </div>
                  <div>
                    <p className="font-semibold text-slate-800">
                      {meal.food_name}
                    </p>
                    <p className="mt-1 text-xs text-slate-500">
                      {cap(meal.meal_type)} · {meal.entry_date}
                    </p>
                  </div>
                </div>
                <p className="font-bold text-slate-800">
                  {Math.round(meal.calories)} kcal
                </p>
              </div>
            ))}
          </div>
        )}
      </section>

      <div className="rounded-2xl border border-amber-100 bg-amber-50 px-5 py-4 text-xs leading-5 text-amber-800">
        Nutrition values are estimates and may vary based on food portions and
        recipes. This application provides general nutrition information, not
        medical advice.
      </div>

      <Disclaimer />
    </div>
  );
}
