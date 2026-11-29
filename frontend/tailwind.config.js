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
        // Deep navigation navy
        navy: {
          950: '#0F1C26',
          900: '#172B3A',
          850: '#1D3447',
          800: '#243F54',
          700: '#32546D',
          600: '#436B8A',
        },
        // Professional teal accent
        teal: {
          DEFAULT: '#167D83',
          hover: '#126469',
          light: '#E6F4F5',
          border: '#B8E0E3',
        },
        // Muted secondary blue
        blue: {
          slate: '#4B83A6',
          'slate-light': '#EDF4F9',
        },
        // Enterprise surface & neutrals
        surface: {
          DEFAULT: '#FFFFFF',
          subtle: '#F8FAFC',
          muted: '#F1F5F9',
        },
        // Semantic alerts
        alert: {
          critical: '#C94C4C',
          'critical-bg': '#FDF2F2',
          'critical-border': '#F8C8C8',
          warning: '#D99A32',
          'warning-bg': '#FEF9EE',
          'warning-border': '#F7E1B5',
          success: '#38866B',
          'success-bg': '#F0FDF4',
          'success-border': '#BBF7D0',
        },
      },
      fontFamily: {
        sans: [
          '"Neue Haas Grotesk Text Pro"',
          '"Neue Haas Grotesk Display Pro"',
          '"Neue Haas Grotesk"',
          '"Helvetica Neue"',
          'Helvetica',
          'Arial',
          'sans-serif',
        ],
        display: [
          '"Neue Haas Grotesk Display Pro"',
          '"Neue Haas Grotesk Text Pro"',
          '"Neue Haas Grotesk"',
          '"Helvetica Neue"',
          'Helvetica',
          'Arial',
          'sans-serif',
        ],
        mono: ['"JetBrains Mono"', '"Fira Code"', 'Consolas', 'monospace'],
      },
      fontWeight: {
        normal: '400',
        nav: '450',
        medium: '500',
        card: '550',
        semibold: '600',
        heading: '650',
        bold: '700',
      },
      letterSpacing: {
        tighter: '-0.03em',
        tight: '-0.02em',
        normal: '0em',
        wide: '0.02em',
        wider: '0.04em',
        widest: '0.08em',
      },
      boxShadow: {
        'subtle': '0 1px 3px 0 rgba(15, 23, 42, 0.05), 0 1px 2px -1px rgba(15, 23, 42, 0.05)',
        'card': '0 1px 3px 0 rgba(15, 23, 42, 0.04), 0 2px 4px -1px rgba(15, 23, 42, 0.03)',
        'elevated': '0 4px 6px -1px rgba(15, 23, 42, 0.06), 0 2px 4px -2px rgba(15, 23, 42, 0.04)',
      },
    },
  },
  plugins: [],
}
