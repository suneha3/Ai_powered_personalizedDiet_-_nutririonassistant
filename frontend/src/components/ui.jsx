export const ErrorBox = ({ msg }) => msg ? <div className="rounded-xl border border-red-100 bg-red-50 px-4 py-3 text-sm text-red-700">{msg}</div> : null;
export const Empty = ({ title, text, children }) => (
  <div className="rounded-2xl border border-dashed border-slate-200 bg-white/60 p-8 text-center">
    <p className="font-semibold text-slate-700">{title}</p>
    <p className="mt-1 text-sm text-slate-500">{text}</p>
    <div className="mt-4">{children}</div>
  </div>
);
export const Stat = ({ label, value, unit, hint }) => (
  <div className="card">
    <p className="label">{label}</p>
    <p className="text-2xl font-bold text-slate-900">{value}<span className="ml-1 text-sm font-medium text-slate-400">{unit}</span></p>
    {hint && <p className="mt-1 text-xs text-slate-500">{hint}</p>}
  </div>
);
export const Bar = ({ label, value, max, unit = 'g' }) => {
  const pct = Math.min(100, max ? (value / max) * 100 : 0);
  return (
    <div>
      <div className="mb-1 flex justify-between text-xs"><span className="font-medium text-slate-600">{label}</span>
        <span className="text-slate-500">{Math.round(value)} / {Math.round(max)} {unit}</span></div>
      <div className="h-2 rounded-full bg-slate-100"><div className="h-2 rounded-full bg-brand-500" style={{ width: `${pct}%` }} /></div>
    </div>
  );
};
export const PageTitle = ({ title, sub, children }) => (
  <div className="mb-6 flex flex-wrap items-end justify-between gap-3">
    <div><h1 className="text-2xl font-bold text-slate-900">{title}</h1>{sub && <p className="text-sm text-slate-500">{sub}</p>}</div>
    {children}
  </div>
);
export const Disclaimer = () => (
  <p className="text-xs text-slate-400">Nutrition values are estimates and depend on portion size and recipe. This app gives general information, not medical advice.</p>
);
