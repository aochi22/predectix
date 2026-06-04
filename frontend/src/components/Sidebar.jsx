import { useState } from 'react'
import { useTickers } from '../hooks/useApi'

const API = 'http://100.86.17.82:8000'

const SIGNAL_COLORS = {
  Bullish: '#089981', Neutral: '#f0c040', Correction: '#f7941d', Crush: '#f23645'
}

export default function Sidebar({ ticker, setTicker }) {
  const tickers = useTickers()
  const [newSymbol, setNewSymbol] = useState('')
  const [showForm, setShowForm] = useState(false)

  async function handleAdd() {
    const sym = newSymbol.trim().toUpperCase()
    if (!sym) return
    await fetch(`${API}/tickers/add`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ symbol: sym, name: sym }),
    }).catch(() => {})
    setNewSymbol('')
    setShowForm(false)
    window.location.reload()
  }

  return (
    <div style={{ width: '220px', background: '#1e222d', borderRight: '1px solid #2a2e39', display: 'flex', flexDirection: 'column', overflow: 'hidden' }}>
      <div style={{ padding: '16px 16px 8px', borderBottom: '1px solid #2a2e39' }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <span style={{ fontSize: '11px', fontWeight: 600, color: '#8b949e', letterSpacing: '1px', textTransform: 'uppercase' }}>Watchlist</span>
          <button onClick={() => setShowForm(!showForm)} style={{ background: '#2962ff', border: 'none', color: '#fff', width: '22px', height: '22px', borderRadius: '4px', cursor: 'pointer', fontSize: '16px', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>+</button>
        </div>
        {showForm && (
          <div style={{ marginTop: '10px', display: 'flex', gap: '6px' }}>
            <input value={newSymbol} onChange={e => setNewSymbol(e.target.value)} onKeyDown={e => e.key === 'Enter' && handleAdd()} placeholder="TSLA"
              style={{ flex: 1, background: '#131722', border: '1px solid #363a45', color: '#d1d4dc', padding: '5px 8px', borderRadius: '4px', fontSize: '12px', outline: 'none' }} />
            <button onClick={handleAdd} style={{ background: '#2962ff', border: 'none', color: '#fff', padding: '5px 10px', borderRadius: '4px', cursor: 'pointer', fontSize: '12px' }}>OK</button>
          </div>
        )}
      </div>

      <div style={{ flex: 1, overflowY: 'auto', padding: '8px 0' }}>
        {tickers.map(({ symbol, name }) => {
          const isActive = symbol === ticker
          return (
            <div key={symbol} onClick={() => setTicker(symbol)}
              style={{ padding: '10px 16px', cursor: 'pointer', background: isActive ? 'rgba(41,98,255,0.1)' : 'transparent', borderLeft: isActive ? '2px solid #2962ff' : '2px solid transparent', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
              <div>
                <div style={{ fontSize: '13px', fontWeight: 600, color: isActive ? '#fff' : '#d1d4dc' }}>{symbol}</div>
                <div style={{ fontSize: '10px', color: '#8b949e', marginTop: '1px' }}>{name}</div>
              </div>
            </div>
          )
        })}
      </div>

      <div style={{ padding: '12px 16px', borderTop: '1px solid #2a2e39', fontSize: '10px', color: '#8b949e' }}>
        FinBERT · XGBoost · Airflow
      </div>
    </div>
  )
}
