import { NavLink, Outlet, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

const links = [
  ['/dashboard', 'Dashboard'], ['/recognize', 'Recognize Food'], ['/nutrition', 'Nutrition'],
  ['/meal-planner', 'Meal Planner'], ['/diary', 'Food Diary'], ['/reports', 'Reports'], ['/profile', 'Profile'],
];
const cls = ({ isActive }) =>
  `whitespace-nowrap rounded-xl px-3 py-2 text-sm font-medium transition ${isActive ? 'bg-brand-100 text-brand-700' : 'text-slate-600 hover:bg-slate-100'}`;

export default function AppLayout() {
  const { user, logout } = useAuth();
  const nav = useNavigate();
  return (
    <div className="min-h-screen md:flex">
      <aside className="border-b border-slate-100 bg-white md:sticky md:top-0 md:h-screen md:w-60 md:shrink-0 md:border-b-0 md:border-r">
        <div className="flex items-center justify-between px-4 py-3 md:block md:px-5 md:py-6">
          <span className="text-xl font-bold text-brand-700">🥗 NutriAI</span>
          <button className="text-xs text-slate-500 md:hidden" onClick={() => { logout(); nav('/'); }}>Logout</button>
        </div>
        <nav className="flex gap-1 overflow-x-auto px-3 pb-3 md:flex-col md:px-3">
          {links.map(([to, label]) => <NavLink key={to} to={to} className={cls}>{label}</NavLink>)}
        </nav>
        <div className="hidden px-5 pt-6 md:block">
          <p className="truncate text-sm font-semibold">{user?.full_name}</p>
          <p className="truncate text-xs text-slate-500">{user?.email}</p>
          <button className="btn-ghost mt-3 w-full" onClick={() => { logout(); nav('/'); }}>Logout</button>
        </div>
      </aside>
      <main className="mx-auto w-full max-w-6xl flex-1 p-4 md:p-8"><Outlet /></main>
    </div>
  );
}
