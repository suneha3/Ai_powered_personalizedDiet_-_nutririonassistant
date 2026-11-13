import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import api, { errMsg } from '../services/api';
import { useAuth } from '../context/AuthContext';
import { ErrorBox } from '../components/ui';

export default function Register() {
  const [f, setF] = useState({ full_name: '', email: '', password: '' });
  const [err, setErr] = useState(''); const [busy, setBusy] = useState(false);
  const { saveSession } = useAuth(); const nav = useNavigate();
  const set = (k) => (e) => setF({ ...f, [k]: e.target.value });
  const submit = async (e) => {
    e.preventDefault(); setErr(''); setBusy(true);
    try { const { data } = await api.post('/auth/register', f); saveSession(data); nav('/onboarding'); }
    catch (x) { setErr(errMsg(x)); } finally { setBusy(false); }
  };
  return (
    <div className="grid min-h-screen place-items-center p-4">
      <form onSubmit={submit} className="card w-full max-w-md space-y-4">
        <h1 className="text-2xl font-bold">Create your account</h1>
        <div><label className="label">Full name</label><input className="input" required value={f.full_name} onChange={set('full_name')} /></div>
        <div><label className="label">Email</label><input className="input" type="email" required value={f.email} onChange={set('email')} /></div>
        <div><label className="label">Password (min 8 characters)</label><input className="input" type="password" required minLength={8} value={f.password} onChange={set('password')} /></div>
        <ErrorBox msg={err} />
        <button className="btn w-full" disabled={busy}>{busy ? 'Creating…' : 'Register'}</button>
        <p className="text-center text-sm text-slate-500">Already registered? <Link className="font-semibold text-brand-700" to="/login">Log in</Link></p>
      </form>
    </div>
  );
}
