import { useNavigate } from 'react-router-dom';
import ProfileForm from '../components/ProfileForm';
import { useAuth } from '../context/AuthContext';

export default function Onboarding() {
  const { user, refresh } = useAuth(); const nav = useNavigate();
  return (
    <div className="mx-auto max-w-2xl p-4 py-10">
      <h1 className="text-2xl font-bold">Tell us about yourself</h1>
      <p className="mb-6 text-sm text-slate-500">We use this to estimate your daily calorie needs and personalize meals. These are general estimates, not medical advice.</p>
      <div className="card"><ProfileForm initial={{ full_name: user?.full_name || '' }} submitLabel="Save and continue" onSaved={async () => { await refresh(); nav('/dashboard'); }} /></div>
    </div>
  );
}
