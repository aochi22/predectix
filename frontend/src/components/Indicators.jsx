import { AreaChart, Area, LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts'
import { MOCK_DATA } from '../data/mockData'

function MiniTooltip({ active, payload, label }) {
  if (!active || !payload?.length) return null
  return (
    <div style={{ background: '#1e222d', border: '1px solid #2a2e39', padding: '4px 8px', borderRadius: '4px', fontSize: '11px' }}>
      <span style={{ color: '#8b949e' }}>{label}: </span>
      <span style={{ color: '#d1d4dc' }}>{payload[0]?.value?.toFixed(2)}</span>
    </div>
  )
}

export default function Indicators({ ticker }) {
  const data = MOCK_DATA[ticker] || MOCK_DATA['QQQ']
  const candles = data.candles.slice(-60)

  const rsiData = candles.map((c, i) => ({
    date: c.date,
    rsi: Math.max(10, Math.min(90, data.rsi + (Math.random() - 0.5) * 20 - (i - 59) * 0.1)),
  }))

  const macdData = candles.map((c, i) => ({
    date: c.date,
    macd: data.macd + (Math.random() - 0.5) * 3 - (i - 59) * 0.05,
  }))

  const sentData = candles.map((c, i) => ({
    date: c.date,
    sent: Math.max(-1, Math.min(1, data.sentiment + (Math.random() - 0.5) * 0.4)),
  }))

  const panels = [
    { label: 'RSI', data: rsiData, key: 'rsi', color: '#2962ff', yDomain: [0, 100], refLines: [30, 70] },
    { label: 'MACD', data: macdData, key: 'macd', color: data.macd > 0 ? '#089981' : '#f23645', yDomain: ['auto', 'auto'] },
    { label: 'Sentiment', data: sentData, key: 'sent', color: data.sentiment > 0 ? '#089981' : '#f23645', yDomain: [-1, 1] },
  ]

  return (
    <div style={{
      height: '100px', borderTop: '1px solid #2a2e39',
      display: 'flex', background: '#131722',
    }}>
      {panels.map(({ label, data: pdata, key, color, yDomain }) => (
        <div key={label} style={{ flex: 1, borderRight: '1px solid #2a2e39', padding: '4px 4px 0', position: 'relative' }}>
          <div style={{ fontSize: '10px', color: '#8b949e', position: 'absolute', top: '4px', left: '8px', zIndex: 1, fontWeight: 600 }}>
            {label}: <span style={{ color }}>{pdata[pdata.length - 1][key]?.toFixed(2)}</span>
          </div>
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={pdata} margin={{ top: 16, right: 4, bottom: 0, left: 0 }}>
              <defs>
                <linearGradient id={`grad-${key}`} x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor={color} stopOpacity={0.3} />
                  <stop offset="95%" stopColor={color} stopOpacity={0} />
                </linearGradient>
              </defs>
              <XAxis dataKey="date" hide />
              <YAxis domain={yDomain} hide />
              <Tooltip content={<MiniTooltip />} />
              <Area type="monotone" dataKey={key} stroke={color} strokeWidth={1.5} fill={`url(#grad-${key})`} dot={false} />
            </AreaChart>
          </ResponsiveContainer>
        </div>
      ))}
    </div>
  )
}
