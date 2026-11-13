import { Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

const features = [
  ['📸', 'Food image recognition', 'Upload a photo and a MobileNetV2 deep-learning model predicts the dish with a confidence score. Correct it if needed.'],
  ['🔢', 'Calories & macros', 'Protein, carbs, fat, fibre and calories for Indian and international foods, adjustable by serving size.'],
  ['🍽️', 'Personalized meal plans', 'Breakfast, lunch, snack and dinner ideas based on your BMI, TDEE, goal, diet and allergies.'],
  ['📒', 'Daily food diary', 'Log meals, edit servings and review your history. Everything is saved in your account.'],
  ['📈', 'Weekly progress reports', 'Calorie and protein trends, favourite foods and weight change with clear charts.'],
  ['🔒', 'Private & secure', 'Hashed passwords and JWT-protected data that only you can see.'],
];

export default function Landing() {
  const { user } = useAuth();
  return (
    <div>
      <header className="mx-auto flex max-w-6xl items-center justify-between px-5 py-5">
        <span className="text-xl font-bold text-brand-700">🥗 NutriAI</span>
        <div className="flex gap-2">
          {user ? <Link className="btn" to="/dashboard">Open dashboard</Link> : <><Link className="btn-ghost" to="/login">Log in</Link><Link className="btn" to="/register">Get started</Link></>}
        </div>
      </header>
      <section className="mx-auto max-w-4xl px-5 py-16 text-center">
        <p className="mx-auto mb-4 w-fit rounded-full bg-brand-100 px-3 py-1 text-xs font-semibold text-brand-700">AI-powered nutrition assistant</p>
        <h1 className="text-4xl font-bold leading-tight text-slate-900 md:text-6xl">Eat smarter with a photo and a plan.</h1>
        <p className="mx-auto mt-5 max-w-2xl text-lg text-slate-600">Recognize your food, understand its nutrition, and follow a meal plan built around your body, goals and preferences.</p>
        <div className="mt-8 flex justify-center gap-3"><Link className="btn px-6 py-3" to="/register">Create free account</Link><a className="btn-ghost px-6 py-3" href="#features">See features</a></div>
      </section>
      <section id="features" className="mx-auto grid max-w-6xl gap-4 px-5 pb-16 sm:grid-cols-2 lg:grid-cols-3">
        {features.map(([i, t, d]) => <div key={t} className="card"><div className="text-3xl">{i}</div><h3 className="mt-3 font-semibold">{t}</h3><p className="mt-1 text-sm text-slate-600">{d}</p></div>)}
      </section>
      <footer className="border-t border-slate-100 py-8 text-center text-xs text-slate-400">
        Nutrition values are estimates. NutriAI provides general information and is not medical advice. · University IROP project
      </footer>
    </div>
  );
}
