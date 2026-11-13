export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      fontFamily: { sans: ['Inter', 'system-ui', 'sans-serif'] },
      colors: { brand: { 50: '#f1f8f3', 100: '#dff0e4', 200: '#bfe0c9', 500: '#4caf6e', 600: '#3a9459', 700: '#2f7848' } },
    },
  },
  plugins: [],
};
