import type { Config } from 'tailwindcss';

const config: Config = {
  darkMode: 'class',
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: {
        // Sleek neutral dark obsidian & charcoal surfaces (90% of UI)
        obsidian: {
          950: '#09090B', // Primary deep charcoal/obsidian canvas
          900: '#101114', // Elevated section surface
          850: '#141519', // Card surface
          800: '#1A1C21', // Hover / interactive surface
          700: '#272930', // Hairline borders & muted controls
        },
        // Restrained botanical accent (used sparingly — ~10% of UI)
        forest: {
          950: '#09090B',
          900: '#101114',
          800: '#14261E',
          700: '#193529',
          600: '#1F4736',
        },
        emerald: {
          400: '#34D399',
          500: '#10B981',
          600: '#059669',
        },
        lime: {
          300: '#BEF264',
          400: '#A3E635',
          500: '#84CC16',
        },
        text: {
          primary: '#FAFAFA',
          secondary: '#A1A1AA',
          muted: '#71717A',
        },
      },
      fontFamily: {
        display: ['"Plus Jakarta Sans"', 'Inter', 'system-ui', 'sans-serif'],
        sans: ['Inter', 'system-ui', 'sans-serif'],
        mono: ['"JetBrains Mono"', 'monospace'],
      },
      boxShadow: {
        glass: '0 18px 48px rgba(0, 0, 0, 0.55)',
        subtle: '0 1px 0 0 rgba(255, 255, 255, 0.06) inset',
      },
      backgroundImage: {
        'hero-vignette':
          'linear-gradient(105deg, rgba(9, 9, 11, 0.94) 0%, rgba(9, 9, 11, 0.78) 52%, rgba(9, 9, 11, 0.45) 100%)',
      },
    },
  },
  plugins: [],
};

export default config;
