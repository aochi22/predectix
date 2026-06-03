export default function Header({ ticker, data, loading }) {
  if (loading || !data?.data?.length) {
    return (
      <div style={{ background: '#1e222d', borderBottom: '1px solid #2a2e39', padding: '10px 20px', display: 'flex', alignItems: 'center', gap: '12px' }}>
        <span style={{ fontSize: '20px', fontWeight: 700, color: '#f0f3fa' }}>{ticker}</span>
        <span style={{ fontSize: '12px', color: '#8b949e' }}>{loading ? 'Chargement...' : 'Aucune donnée'}</span>
        <div style={{ marginLeft: 'auto', fontSize: '11px', color: '#8b949e' }}>SentixPredict Pro · Academic Prototype v2.0</div>
      </div>
    )
  }

  const candles = data.data
  const last = candles[candles.length - 1]
  const prev = candles[candles.length - 2]
  const change = last.close - prev.close
  const changePct = (change / prev.close) * 100
  const isUp = change >= 0

  return (
    <div style={{ background: '#1e222d', borderBottom: '1px solid #2a2e39', padding: '10px 20px', display: 'flex', alignItems: 'center', gap: '24px' }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
        <span style={{ fontSize: '20px', fontWeight: 700, color: '#f0f3fa' }}>{ticker}</span>
        <span style={{ fontSize: '22px', fontWeight: 600, color: '#f0f3fa' }}>{last.close.toFixed(2)}</span>
        <span style={{ fontSize: '14px', fontWeight: 600, color: isUp ? '#089981' : '#f23645', background: isUp ? 'rgba(8,153,129,0.1)' : 'rgba(242,54,69,0.1)', padding: '2px 8px', borderRadius: '4px' }}>
          {isUp ? '+' : ''}{change.toFixed(2)} ({isUp ? '+' : ''}{changePct.toFixed(2)}%)
        </span>
      </div>
      <div style={{ display: 'flex', gap: '20px', fontSize: '12px', color: '#8b949e' }}>
        <span>H: <span style={{ color: '#d1d4dc' }}>{last.high.toFixed(2)}</span></span>
        <span>L: <span style={{ color: '#d1d4dc' }}>{last.low.toFixed(2)}</span></span>
        <span>O: <span style={{ color: '#d1d4dc' }}>{last.open.toFixed(2)}</span></span>
        <span>Vol: <span style={{ color: '#d1d4dc' }}>{(last.volume / 1e6).toFixed(1)}M</span></span>
      </div>
      <div style={{ marginLeft: 'auto', fontSize: '11px', color: '#8b949e' }}>SentixPredict Pro · Academic Prototype v2.0</div>
    </div>
  )
}
