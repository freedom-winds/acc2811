/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{vue,ts,tsx}'],
  theme: {
    extend: {
      colors: {
        surface: '#f6f4f0',
        ink: '#1d2433',
        accent: {
          50: '#eef6ff',
          100: '#d9ecff',
          200: '#afd8ff',
          300: '#7ec1ff',
          400: '#4a9df4',
          500: '#2f7cd7',
          600: '#255fb3',
        },
        warm: {
          50: '#fff8ef',
          100: '#fdebd4',
          200: '#fbd7aa',
          300: '#f6bd75',
        },
      },
      fontFamily: {
        sans: ['"Space Grotesk"', '"Noto Sans SC"', 'sans-serif'],
      },
      boxShadow: {
        float: '0 14px 40px -18px rgba(34, 58, 100, 0.25)',
      },
      keyframes: {
        riseIn: {
          '0%': { opacity: '0', transform: 'translateY(8px)' },
          '100%': { opacity: '1', transform: 'translateY(0)' },
        },
      },
      animation: {
        riseIn: 'riseIn 0.35s ease-out',
      },
    },
  },
  plugins: [require('@tailwindcss/forms')],
}
