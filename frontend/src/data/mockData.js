export const TICKERS = ['QQQ', 'AAPL', 'SPY', 'MSFT', 'NVDA']

function generateCandles(basePrice, days = 90) {
  const candles = []
  let price = basePrice
  const start = new Date('2026-01-01')
  for (let i = 0; i < days; i++) {
    const date = new Date(start)
    date.setDate(start.getDate() + i)
    if (date.getDay() === 0 || date.getDay() === 6) continue
    const change = (Math.random() - 0.48) * price * 0.02
    const open = price
    const close = price + change
    const high = Math.max(open, close) + Math.random() * price * 0.008
    const low = Math.min(open, close) - Math.random() * price * 0.008
    candles.push({
      date: date.toISOString().split('T')[0],
      open: +open.toFixed(2),
      high: +high.toFixed(2),
      low: +low.toFixed(2),
      close: +close.toFixed(2),
      volume: Math.floor(Math.random() * 50000000 + 20000000),
    })
    price = close
  }
  return candles
}

export const MOCK_DATA = {
  QQQ:  { candles: generateCandles(480), signal: 'Bullish',    prob: 0.78, rsi: 61.2, macd: 2.4,  sentiment: 0.42 },
  AAPL: { candles: generateCandles(210), signal: 'Neutral',    prob: 0.61, rsi: 52.8, macd: 0.8,  sentiment: 0.18 },
  SPY:  { candles: generateCandles(560), signal: 'Bullish',    prob: 0.71, rsi: 58.4, macd: 1.9,  sentiment: 0.35 },
  MSFT: { candles: generateCandles(415), signal: 'Correction', prob: 0.55, rsi: 44.1, macd: -1.2, sentiment: -0.12 },
  NVDA: { candles: generateCandles(950), signal: 'Crush',      prob: 0.82, rsi: 32.6, macd: -4.8, sentiment: -0.54 },
}
