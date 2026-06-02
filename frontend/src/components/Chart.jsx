import { ComposedChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell } from 'recharts'
import { MOCK_DATA } from '../data/mockData'

function CandlestickBar(props) {
  const { x, y, width, height, payload } = props
  if (!payload) return null
  const { open, close, high, low } = payload
  const isUp = close >= open
  const color = isUp ? '#089981' : '#f23645'
  const bodyTop = Math.min(open, close)
  const bodyBot = Math.max(open, close)
  const scale = props.scale || 1

  return (
    <g>
      <line x1={x + width / 2} x2={x + width / 2} y1={y} y2={y + height} stroke={color} strokeWidth={1} />
      <rect
        x={x + 1} width={Math.max(width - 2, 1)}
        y={props.yScale ? props.yScale(bodyTop) : y}
        height={Math.max(Math.abs((props.yScale ? props.yScale(bodyTop) - props.yScale(bodyBot) : height)), 1)}
        fill={color} stroke={color}
      />
    </g>
  )
}

const CustomTooltip = ({ active, payload }) => {
  if (!active || !payload?.length) return null
  const d = payload[0]?.payload
  if (!d) return null
  const isUp = d.close >= d.open
  return (
    <div style={{
      background: '#1e222d', border: '1px solid #2a2e39',
      padding: '8px 12px', borderRadius: '4px', fontSize: '12px',
    }}>
      <div style={{ color: '#8b949e', marginBottom: '4px' }}>{d.date}</div>
      {[['O', d.open], ['H', d.high], ['L', d.low], ['C', d.close]].map(([k, v]) => (
        <div key={k} style={{ display: 'flex', gap: '8px', color: k === 'C' ? (isUp ? '#089981' : '#f23645') : '#d1d4dc' }}>
          <span style={{ color: '#8b949e', width: '12px' }}>{k}</span>
          <span>{v?.toFixed(2)}</span>
        </div>
      ))}
    </div>
  )
}

export default function Chart({ ticker }) {
  const data = MOCK_DATA[ticker] || MOCK_DATA['QQQ']
  const candles = data.candles.slice(-60)

  const chartData = candles.map(c => ({
    ...c,
    range: [c.low, c.high],
    body: [Math.min(c.open, c.close), Math.max(c.open, c.close)],
  }))

  const prices = candles.flatMap(c => [c.high, c.low])
  const minP = Math.min(...prices) * 0.998
  const maxP = Math.max(...prices) * 1.002

  return (
    <div style={{ flex: 1, padding: '8px 8px 0', minHeight: 0 }}>
      <ResponsiveContainer width="100%" height="100%">
        <ComposedChart data={chartData} margin={{ top: 4, right: 50, bottom: 0, left: 0 }}>
          <XAxis dataKey="date" hide />
          <YAxis
            domain={[minP, maxP]} orientation="right"
            tickFormatter={v => v.toFixed(0)} width={50}
            tick={{ fill: '#8b949e', fontSize: 11 }}
            axisLine={false} tickLine={false}
          />
          <Tooltip content={<CustomTooltip />} />
          <Bar dataKey="range" shape={(props) => {
            const { x, width, value, payload } = props
            if (!payload || !value) return null
            const isUp = payload.close >= payload.open
            const color = isUp ? '#089981' : '#f23645'
            return <line x1={x + width / 2} x2={x + width / 2} y1={props.y} y2={props.y + props.height} stroke={color} strokeWidth={1.5} />
          }}>
            {chartData.map((_, i) => <Cell key={i} />)}
          </Bar>
          <Bar dataKey="body" shape={(props) => {
            const { x, width, payload } = props
            if (!payload) return null
            const isUp = payload.close >= payload.open
            const color = isUp ? '#089981' : '#f23645'
            return (
              <rect
                x={x + 1} y={props.y}
                width={Math.max(width - 2, 1)}
                height={Math.max(props.height, 1)}
                fill={color} stroke={color}
              />
            )
          }}>
            {chartData.map((_, i) => <Cell key={i} />)}
          </Bar>
        </ComposedChart>
      </ResponsiveContainer>
    </div>
  )
}
