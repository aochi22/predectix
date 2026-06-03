import { useState, useEffect } from 'react'

const API = 'http://100.86.17.82:8000'

export function useTickers() {
  const [tickers, setTickers] = useState([])
  useEffect(() => {
    fetch(`${API}/tickers`)
      .then(r => r.json())
      .then(d => setTickers(d.tickers || []))
      .catch(() => setTickers([
        { symbol: 'QQQ', name: 'Invesco QQQ ETF' },
        { symbol: 'AAPL', name: 'Apple Inc.' },
        { symbol: 'SPY', name: 'SPDR S&P 500 ETF' },
        { symbol: 'MSFT', name: 'Microsoft Corp.' },
        { symbol: 'NVDA', name: 'NVIDIA Corp.' },
      ]))
  }, [])
  return tickers
}

export function useTickerData(ticker) {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  useEffect(() => {
    if (!ticker) return
    setLoading(true)
    fetch(`${API}/data/${ticker}`)
      .then(r => r.json())
      .then(d => { setData(d); setLoading(false) })
      .catch(() => { setData(null); setLoading(false) })
  }, [ticker])
  return { data, loading }
}

export function useSignal(ticker, features) {
  const [signal, setSignal] = useState(null)
  const [loading, setLoading] = useState(false)

  function runInference() {
    if (!features) return
    setLoading(true)
    fetch(`${API}/predict`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ ticker, features }),
    })
      .then(r => r.json())
      .then(d => { setSignal(d); setLoading(false) })
      .catch(() => setLoading(false))
  }

  return { signal, loading, runInference }
}
