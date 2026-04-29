/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        ios: {
          blue: '#007aff',
          green: '#34c759',
          red: '#ff3b30',
          orange: '#ff9500',
          yellow: '#ffcc00',
          pink: '#ff2d55',
          purple: '#af52de',
          teal: '#5ac8fa',
          indigo: '#5856d6',
          gray: {
            50: '#f2f2f7',
            100: '#e5e5ea',
            200: '#d1d1d6',
            300: '#c7c7cc',
            400: '#aeaeb2',
            500: '#8e8e93',
            600: '#636366',
            700: '#48484a',
            800: '#3a3a3c',
            900: '#1c1c1e',
          },
        },
      },
      fontFamily: {
        sans: ['-apple-system', 'BlinkMacSystemFont', 'SF Pro Display', 'Helvetica Neue', 'Arial', 'sans-serif'],
      },
      borderRadius: {
        'ios': '16px',
        'ios-sm': '10px',
      },
      boxShadow: {
        'ios': '0 2px 10px rgba(0,0,0,0.05)',
        'ios-lg': '0 4px 20px rgba(0,0,0,0.1)',
      },
    },
  },
  plugins: [],
}
