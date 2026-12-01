/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        navy: {
          950: '#f7f6f2',
          900: '#ffffff',
          850: '#f1f0eb',
          800: '#e8e6df',
          700: '#d8d5cc',
          600: '#b8b4aa',
        },
        brand: {
          50: '#f2f1ff',
          100: '#e5e3ff',
          200: '#cecbff',
          300: '#aaa6ee',
          400: '#7772d4',
          500: '#625dc2',
          600: '#514da8',
          700: '#45418c',
          800: '#39366f',
          900: '#2d2b56',
        }
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', '-apple-system', 'sans-serif'],
        serif: ['Lora', 'Georgia', 'serif'],
        mono: ['JetBrains Mono', 'Fira Code', 'monospace']
      }
    },
  },
  plugins: [],
}
