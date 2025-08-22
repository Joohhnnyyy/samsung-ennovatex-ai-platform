/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./src/**/*.{js,jsx,ts,tsx}",
    "./public/index.html"
  ],
  theme: {
    extend: {
      colors: {
        samsung: {
          blue: '#1428A0',
          lightBlue: '#3D5AFE',
          darkBlue: '#0F1E7A',
          black: '#000000',
          gray: '#F5F5F7',
          darkGray: '#4D4D4D',
          white: '#FFFFFF',
          accent: '#FF6900'
        }
      },
      fontFamily: {
        sans: ['Samsung Sharp Sans', 'system-ui', 'sans-serif'],
        display: ['Samsung One', 'system-ui', 'sans-serif']
      },
      boxShadow: {
        'samsung': '0 4px 12px rgba(0, 0, 0, 0.08)',
        'samsung-hover': '0 8px 24px rgba(0, 0, 0, 0.12)'
      },
      borderRadius: {
        'samsung': '0.75rem'
      },
      animation: {
        'samsung-pulse': 'samsung-pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite'
      },
      keyframes: {
        'samsung-pulse': {
          '0%, 100%': { opacity: 1 },
          '50%': { opacity: 0.5 }
        }
      }
    },
  },
  plugins: [],
}
