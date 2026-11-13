import { useState } from 'react';
import FoodPicker from '../components/FoodPicker';
import NutritionCard from '../components/NutritionCard';
import { PageTitle } from '../components/ui';

export default function Nutrition() {
  const [food, setFood] = useState(null);
  return (
    <div>
      <PageTitle title="Nutrition Analysis" sub="Look up any food, change the serving size and see calories and macros." />
      <div className="grid gap-6 lg:grid-cols-2">
        <div className="card"><h3 className="mb-3 font-semibold">Search the food database</h3><FoodPicker onPick={setFood} /></div>
        {food ? <NutritionCard food={food} /> : <div className="card text-sm text-slate-500">Pick a food to see its nutrition breakdown.</div>}
      </div>
    </div>
  );
}
