import { useState } from 'react'
import { useSignal } from '../hooks/useApi'

const SIGNALS = {
  Bullish:    { color: '#089981', label: 'BULLISH' },
  Neutral:    { color: '#f0c040', label: 'NEUTRAL' },
  Correction: { color: '#f7941d', label: 'CORRECTION' },
  Crush:      { color: '#f23645', label: 'CRUSH' },
}

function Gauge({ signal, prob }) {
  const cfg = SIGNALS[signal] || SIGNALS.Neutral
  const gaugeVal = prob * 100
  const angle = 180 - (gaugeVal / 100 * 180)
  const rad = (angle * Math.PI) / 180
  const cx = 100, cy = 90, r = 70
  const nx = cx + r * Math.cos(rad)
  const ny = cy - r * Math.sin(rad)

  return (
    <svg viewBox="0 0 200 110" style={{ width: '100%', maxWidth: '240px' }}>
      {[['#f23645', 180, 135], ['#f7941d', 135, 90], ['#f0c040', 90, 45], ['#089981', 45, 0]].map(([color, from, to]) => {
        const f = (from * Math.PI) / 180, t = (to * Math.PI) / 180
        const x1 = cx + r * Math.cos(f), y1 = cy - r * Math.sin(f)
        const x2 = cx + r * Math.cos(t), y2 = cy - r * Math.sin(t)
        return <path key={color} d={`M ${x1} ${y1} A ${r} ${r} 0 0 1 ${x2} ${y2}`} fill="none" stroke={color} strokeWidth="12" strokeLinecap="round" opacity="0.8" />
      })}
      <line x1={cx} y1={cy} x2={nx} y2={ny} stroke="#d1d4dc" strokeWidth="2.5" strokeLinecap="round" />
      <circle cx={cx} cy={cy} r="5" fill={cfg.color} />
      <text x="22" y="105" fill="#f23645" fontSize="9" fontWeight="600">BEAR</text>
      <text x="162" y="105" fill="#089981" fontSize="9" fontWeight="600">BULL</text>
      <text x={cx} y={cy - 20} fill={cfg.color} fontSize="13" fontWeight="700" textAnchor="middle">{cfg.label}</text>
    </svg>
  )
}

export default function Signal({ ticker, data }) {
  const candles = data?.data
  const last = candles?.[candles.length - 1]

  const features = last ? {
    Close: last.close, High: last.high, Low: last.low, Open: last.open,
    Volume: last.volume, RSI: last.rsi, MACD: last.macd,
    MACD_Signal: last.macd * 0.9, ATR: last.close * 0.01,
    SMA_20: last.close * 0.99, SMA_50: last.close * 0.98,
    Volatility: 0.015, sentiment_mean: last.sentiment,
  } : null

  const { signal, loading, runInference } = useSignal(ticker, features)
  const cfg = signal ? (SIGNALS[signal.label] || SIGNALS.Neutral) : null
  const prob = signal ? Math.max(...signal.probability) : 0

  return (
    <div style={{ width: '260px', background: '#1e222d', borderLeft: '1px solid #2a2e39', display: 'flex', flexDirection: 'column', padding: '16px', gap: '16px', overflowY: 'auto' }}>
      <div style={{ fontSize: '11px', fontWeight: 600, color: '#8b949e', letterSpacing: '1px', textTransform: 'uppercase' }}>AI Signal</div>

      <button onClick={runInference} disabled={!features || loading}
        style={{ background: loading ? '#363a45' : '#2962ff', border: 'none', color: '#fff', padding: '10px', borderRadius: '4px', cursor: features ? 'pointer' : 'not-allowed', fontWeight: 600, fontSize: '13px' }}>
        {loading ? 'Analyse...' : '🚀 Run Live Inference'}
      </button>

      {signal && cfg && (
        <>
          <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '8px' }}>
            <Gauge signal={signal.label} prob={prob} />
            <div style={{ padding: '6px 16px', borderRadius: '4px', background: `${cfg.color}20`, border: `1px solid ${cfg.color}40`, color: cfg.color, fontWeight: 700, fontSize: '14px', letterSpacing: '1px' }}>{cfg.label}</div>
            <div style={{ fontSize: '12px', color: '#8b949e' }}>Confidence: <span style={{ color: cfg.color, fontWeight: 600 }}>{(prob * 100).toFixed(1)}%</span></div>
            <div style={{ width: '100%', height: '4px', background: '#2a2e39', borderRadius: '2px' }}>
              <div style={{ width: `${prob * 100}%`, height: '100%', background: cfg.color, borderRadius: '2px', transition: 'width 0.5s' }} />
            </div>
          </div>

          <div style={{ borderTop: '1px solid #2a2e39', paddingTop: '12px' }}>
            <div style={{ fontSize: '11px', color: '#8b949e', marginBottom: '10px', fontWeight: 600, letterSpacing: '1px', textTransform: 'uppercase' }}>Probabilities</div>
            {['Crush', 'Correction', 'Neutral', 'Bullish'].map((label, i) => (
              <div key={label} style={{ marginBottom: '8px' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '3px' }}>
                  <span style={{ fontSize: '11px', color: SIGNALS[label]?.color }}>{label}</span>
                  <span style={{ fontSize: '11px', color: '#d1d4dc' }}>{(signal.probability[i] * 100).toFixed(1)}%</span>
                </div>
                <div style={{ height: '3px', background: '#2a2e39', borderRadius: '2px' }}>
                  <div style={{ width: `${signal.probability[i] * 100}%`, height: '100%', background: SIGNALS[label]?.color, borderRadius: '2px' }} />
                </div>
              </div>
            ))}
          </div>
        </>
      )}

      {last && (
        <div style={{ borderTop: '1px solid #2a2e39', paddingTop: '12px' }}>
          <div style={{ fontSize: '11px', color: '#8b949e', marginBottom: '10px', fontWeight: 600, letterSpacing: '1px', textTransform: 'uppercase' }}>Indicators</div>
          {[
            ['RSI', last.rsi?.toFixed(1), last.rsi > 70 ? '#f23645' : last.rsi < 30 ? '#089981' : '#d1d4dc'],
            ['MACD', last.macd > 0 ? `+${last.macd?.toFixed(2)}` : last.macd?.toFixed(2), last.macd > 0 ? '#089981' : '#f23645'],
            ['Sentiment', last.sentiment > 0 ? `+${last.sentiment?.toFixed(3)}` : last.sentiment?.toFixed(3), last.sentiment > 0 ? '#089981' : '#f23645'],
          ].map(([label, value, color]) => (
            <div key={label} style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '8px' }}>
              <span style={{ fontSize: '12px', color: '#8b949e' }}>{label}</span>
              <span style={{ fontSize: '12px', fontWeight: 600, color }}>{value}</span>
            </div>
          ))}
        </div>
      )}

      <div style={{ borderTop: '1px solid #2a2e39', paddingTop: '12px', fontSize: '10px', color: '#8b949e', lineHeight: '1.5' }}>
        Model: XGBoost · FinBERT NLP<br />
        Data: Yahoo Finance · FRED<br />
        Updated: daily via Airflow
      </div>
    </div>
  )
}
