/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    './src/pages/**/*.{js,ts,jsx,tsx,mdx}',
    './src/components/**/*.{js,ts,jsx,tsx,mdx}',
    './src/app/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  theme: {
    extend: {
      colors: {
        // Meta/Facebook 設計系統色彩
        'meta': {
          'blue': '#1877F2',
          'blue-dark': '#166FE5',
          'blue-light': '#42A5F5',
          'hover': '#166FE5',
          'background': '#F0F2F5',
          'surface': '#FFFFFF',
          'border': '#DADDE1',
          'text': '#1C1E21',
          'text-secondary': '#65676B'
        },
        'gradient': {
          'start': '#e991ba',
          'end': '#80b3ff'
        },
        // 韓國拍貼機風格色彩 - 柔和版本
        'korean': {
          'pink': {
            50: '#fdf2f8',
            100: '#fce7f3',
            200: '#f9d2e8',
            300: '#f4b5d3',
            400: '#e991ba',
            500: '#d97aa0',
            600: '#c2687a',
            700: '#a85968',
            800: '#8b4a56',
            900: '#734047',
          },
          'blue': {
            50: '#f0f7ff',
            100: '#e0efff',
            200: '#c7e0ff',
            300: '#a6ccff',
            400: '#80b3ff',
            500: '#5a95ff',
            600: '#4f7ae8',
            700: '#4461c7',
            800: '#3a4fa0',
            900: '#334180',
          },
          'purple': {
            50: '#f7f3ff',
            100: '#ede6ff',
            200: '#ddd0ff',
            300: '#c5b0ff',
            400: '#a888ff',
            500: '#8b5fff',
            600: '#7a4ae8',
            700: '#6938c7',
            800: '#562ea0',
            900: '#472880',
          },
          'gray': {
            50: '#fafafa',
            100: '#f4f4f5',
            200: '#e4e4e7',
            300: '#d4d4d8',
            400: '#a1a1aa',
            500: '#71717a',
            600: '#52525b',
            700: '#3f3f46',
            800: '#27272a',
            900: '#18181b',
          }
        }
      },
      fontFamily: {
        'korean': ['Noto Sans KR', 'Apple SD Gothic Neo', 'Malgun Gothic', 'sans-serif'],
      },
      animation: {
        'bounce-slow': 'bounce 2s infinite',
        'pulse-slow': 'pulse 3s infinite',
        'gradient': 'gradient 15s ease infinite',
        'float': 'float 6s ease-in-out infinite',
      },
      keyframes: {
        gradient: {
          '0%, 100%': {
            'background-size': '200% 200%',
            'background-position': 'left center'
          },
          '50%': {
            'background-size': '200% 200%',
            'background-position': 'right center'
          },
        },
        float: {
          '0%, 100%': { transform: 'translateY(0px)' },
          '50%': { transform: 'translateY(-20px)' },
        }
      },
      backdropBlur: {
        'xs': '2px',
      }
    },
  },
  plugins: [
    require('@tailwindcss/forms'),
    require('@tailwindcss/typography'),
  ],
}