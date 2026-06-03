import { AreaChart, Area, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts'

const MiniTooltip = ({ active, payload, label }) => {
  if (!active || !payload?.length) return null
  return (
    <div style={{ background: '#1e222d', border: '1px solid #2a2e39', padding: '4px 8px', borderRadius: '4px', fontSize: '11px' }}>
      <span style={{ color: '#8b949e' }}>{label}: </span>
      <span style={{ color: '#d1d4dc' }}>{payload[0]?.value?.toFixed(2)}</span>
    </div>
  )
}

export default function Indicators({ candles }) {
  if (!candles?.length) return null
  const slice = candles.slice(-60)
  const last = slice[slice.length - 1]

  const panels = [
    { label: 'RSI', key: 'rsi', data: slice, color: '#2962ff', domain: [0, 100], value: last?.rsi?.toFixed(1) },
    { label: 'MACD', key: 'macd', data: slice, color: last?.macd >= 0 ? '#089981' : '#f23645', domain: ['auto', 'auto'], value: last?.macd?.toFixed(2) },
    { label: 'Sentiment', key: 'sentiment', data: slice, color: last?.sentiment >= 0 ? '#089981' : '#f23645', domain: [-1, 1], value: last?.sentiment?.toFixed(3) },
  ]

  return (
    <div style={{ height: '100px', borderTop: '1px solid #2a2e39', display: 'flex', background: '#131722' }}>
      {panels.map(({ label, key, data, color, domain, value }) => (
        <div key={label} style={{ flex: 1, borderRight: '1px solid #2a2e39', padding: '4px 4px 0', position: 'relative' }}>
          <div style={{ fontSize: '10px', color: '#8b949e', position: 'absolute', top: '4px', left: '8px', zIndex: 1, fontWeight: 600 }}>
            {label}: <span style={{ color }}>{value}</span>
          </div>
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={data} margin={{ top: 16, right: 4, bottom: 0, left: 0 }}>
              <defs>
                <linearGradient id={`grad-${key}`} x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor={color} stopOpacity={0.3} />
                  <stop offset="95%" stopColor={color} stopOpacity={0} />
                </linearGradient>
              </defs>
              <XAxis dataKey="date" hide />
              <YAxis domain={domain} hide />
              <Tooltip content={<MiniTooltip />} />
              <Area type="monotone" dataKey={key} stroke={color} strokeWidth={1.5} fill={`url(#grad-${key})`} dot={false} />
            </AreaChart>
          </ResponsiveContainer>
        </div>
      ))}
    </div>
  )
}
