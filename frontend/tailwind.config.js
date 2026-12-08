export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        primary: '#4F46E5',
        secondary: '#7C3AED',
        accent: '#06B6D4',
        surface: '#F8FAFC',
        surfaceDark: '#0F172A',
      },
      boxShadow: {
        glass: '0 30px 80px rgba(79, 70, 229, 0.12)',
        soft: '0 18px 40px rgba(15, 23, 42, 0.08)',
      },
      backgroundImage: {
        'hero-gradient': 'radial-gradient(circle at top, rgba(79, 70, 229, 0.16), transparent 40%), radial-gradient(circle at bottom right, rgba(6, 182, 212, 0.18), transparent 32%)',
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
      },
      borderRadius: {
        xl: '1.25rem',
      },
    },
  },
  plugins: [require('@tailwindcss/typography')],
}
