/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{vue,js,ts}'],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        // Litora design tokens
        cream: {
          50:  '#FDFBF7',
          100: '#FAF7F2',
          200: '#F5F0E8',
          300: '#EDE8E0',
          400: '#E8E0D4',
        },
        terracotta: {
          300: '#E8A87C',
          400: '#D4845E',
          500: '#C4714F',
          600: '#B05E3C',
          700: '#8F4A2E',
        },
        ink: {
          50:  '#F5F0EA',
          100: '#F0EBE3',
          200: '#D4C8BC',
          300: '#A89080',
          400: '#7A6A5F',
          500: '#4A3D35',
          600: '#2D2420',
          700: '#1E1916',
          800: '#141210',
          900: '#0D0B09',
        },
        sage: {
          400: '#7AAF8A',
          500: '#5A8A6A',
          600: '#3D6B4E',
        },
      },
      fontFamily: {
        display: ['"Cormorant Garamond"', 'Georgia', 'serif'],
        body: ['Inter', 'system-ui', 'sans-serif'],
      },
      fontSize: {
        'display-xl': ['6rem', { lineHeight: '1', letterSpacing: '-0.02em' }],
        'display-lg': ['4.5rem', { lineHeight: '1.05', letterSpacing: '-0.02em' }],
        'display-md': ['3rem', { lineHeight: '1.1', letterSpacing: '-0.01em' }],
        'display-sm': ['2.25rem', { lineHeight: '1.15' }],
        'display-xs': ['1.5rem', { lineHeight: '1.2' }],
      },
      letterSpacing: {
        editorial: '0.15em',
        wide: '0.08em',
      },
      borderRadius: {
        'book': '0px',
        'card': '1rem',
        'pill': '9999px',
        'input': '0.75rem',
      },
      boxShadow: {
        'card': '0 1px 3px 0 rgba(20,18,16,0.06), 0 1px 2px -1px rgba(20,18,16,0.06)',
        'card-hover': '0 4px 12px -2px rgba(20,18,16,0.1), 0 2px 6px -2px rgba(20,18,16,0.06)',
        'panel': '0 20px 60px -10px rgba(20,18,16,0.15)',
      },
      transitionTimingFunction: {
        'ease-editorial': 'cubic-bezier(0.25, 0.1, 0.25, 1)',
      },
    },
  },
  plugins: [],
}
