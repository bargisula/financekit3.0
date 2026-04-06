// 金額：整數，加千分位
export const formatCurrency = (n: number) =>
  `NT$ ${Math.round(n).toLocaleString('zh-TW')}`;

// 金額（簡短版，用於圖表）：萬/億為單位
export const formatCurrencyShort = (n: number) => {
  const absN = Math.abs(n);
  if (absN >= 1e8) return `${(n / 1e8).toFixed(1)} 億`;
  if (absN >= 1e4) return `${(n / 1e4).toFixed(0)} 萬`;
  return `NT$ ${Math.round(n).toLocaleString('zh-TW')}`;
};

// 百分比：保留一位小數
export const formatPercent = (n: number) => `${n.toFixed(1)}%`;

// 倍數（流動比率）：保留兩位小數
export const formatRatio = (n: number) => `${n.toFixed(2)}x`;
