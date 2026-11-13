import { useEffect, useState } from 'react';
import api from '../services/api';
import ProfileForm from '../components/ProfileForm';
import Spinner from '../components/Spinner';
import { PageTitle, Stat, Disclaimer } from '../components/ui';
import { useAuth } from '../context/AuthContext';

export default function Profile() {
  const [p, setP] = useState(null); const [saved, setSaved] = useState(false);
  const { refresh } = useAuth();
  useEffect(() => { api.get('/profile').then((r) => setP(r.data)); }, []);
  if (!p) return <Spinner label="Loading profile…" />;
  const m = p.metrics;
  return (
    <div>
      <PageTitle title="Profile & Settings" sub={p.email} />
      <div className="mb-6 grid grid-cols-2 gap-4 lg:grid-cols-4">
        <Stat label="BMI" value={m.bmi} hint={m.bmi_category} />
        <Stat label="BMR" value={m.bmr} unit="kcal" hint="Mifflin-St Jeor" />
        <Stat label="TDEE" value={m.tdee} unit="kcal" hint="BMR × activity" />
        <Stat label="Daily target" value={m.target_calories} unit="kcal" hint={`P ${m.macro_targets.protein}g · C ${m.macro_targets.carbs}g · F ${m.macro_targets.fat}g`} />
      </div>
      <div className="card max-w-2xl">
        <ProfileForm initial={p} submitLabel="Update profile" onSaved={(d) => { setP(d); setSaved(true); refresh(); }} />
        {saved && <p className="mt-3 text-sm font-medium text-brand-700">Profile updated ✓ (weight changes are added to your progress chart)</p>}
        <div className="mt-4"><Disclaimer /></div>
      </div>
    </div>
  );
}
