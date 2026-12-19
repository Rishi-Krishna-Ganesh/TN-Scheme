/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx,ts,tsx}'],
  theme: {
    extend: {
      colors: {
        gov: {
          navy: '#0B2545',
          blue: '#133C6C',
          primary: '#1E5AA8',
          light: '#EBF2FA',
          gold: '#D97706',
        },
      },
      fontFamily: {
        sans: ['"Inter"', '"Noto Sans Tamil"', 'system-ui', 'sans-serif'],
        tamil: ['"Noto Sans Tamil"', '"Inter"', 'sans-serif'],
      },
    },
  },
  plugins: [],
};
