/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        // 主色系：深海藍（側邊欄、主要 CTA）
        navy: {
          950: '#0a0f1e',
          900: '#0d1526',
          800: '#111d35',
          700: '#1a2d50',
          600: '#1e3a6e',
        },
        // 強調色：皇家藍（可互動元素、數據亮點）
        royal: {
          600: '#2563eb',
          500: '#3b82f6',
          400: '#60a5fa',
          100: '#dbeafe',
          50:  '#eff6ff',
        },
        // 成功：翡翠綠（正向指標）
        success: {
          600: '#059669',
          500: '#10b981',
          100: '#d1fae5',
          50:  '#ecfdf5',
        },
        // 警示：琥珀橙（需注意）
        warn: {
          600: '#d97706',
          500: '#f59e0b',
          100: '#fef3c7',
          50:  '#fffbeb',
        },
        // 危險：玫瑰紅（負向指標、缺口）
        danger: {
          600: '#dc2626',
          500: '#ef4444',
          100: '#fee2e2',
          50:  '#fef2f2',
        },
        // 中性：冷灰（文字、邊框、背景層次）
        surface: {
          50:  '#f8fafc',
          100: '#f1f5f9',
          200: '#e2e8f0',
          300: '#cbd5e1',
          400: '#94a3b8',
          500: '#64748b',
          600: '#475569',
          700: '#334155',
          800: '#1e293b',
          900: '#0f172a',
        },
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
        mono: ['JetBrains Mono', 'monospace'],
      },
      boxShadow: {
        'card': '0 1px 3px 0 rgba(0,0,0,0.04), 0 1px 2px -1px rgba(0,0,0,0.04)',
        'card-hover': '0 4px 12px 0 rgba(0,0,0,0.08)',
        'panel': '0 8px 32px -4px rgba(0,0,0,0.12)',
        'kpi': 'inset 0 1px 0 rgba(255,255,255,0.1)',
      },
    },
  },
  plugins: [],
}
