export const today = () => new Date().toISOString().slice(0, 10);
export const round = (n, d = 0) => (n == null ? '-' : Number(n).toFixed(d));
export const MEALS = ['breakfast', 'lunch', 'snack', 'dinner'];
export const cap = (s = '') => s.charAt(0).toUpperCase() + s.slice(1).replace(/_/g, ' ');
export const shortDay = (iso) => new Date(iso + 'T00:00:00').toLocaleDateString(undefined, { weekday: 'short' });
