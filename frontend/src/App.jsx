import { useState, useEffect } from 'react'
import Sidebar from './components/Sidebar'
import Chart from './components/Chart'
import Signal from './components/Signal'
import Indicators from './components/Indicators'
import Header from './components/Header'
import { useTickerData } from './hooks/useApi'

const REFRESH_INTERVAL = 60 * 60 * 1000 // 1 heure

export default function App() {
  const [ticker, setTicker] = useState('QQQ')
  const { data, loading } = useTickerData(ticker)

  useEffect(() => {
    const timer = setInterval(() => {
      window.location.reload()
    }, REFRESH_INTERVAL)
    return () => clearInterval(timer)
  }, [])

  return (
    <div style={{ display: 'flex', height: '100vh', overflow: 'hidden' }}>
      <Sidebar ticker={ticker} setTicker={setTicker} />
      <div style={{ flex: 1, display: 'flex', flexDirection: 'column', overflow: 'hidden' }}>
        <Header ticker={ticker} data={data} loading={loading} />
        <div style={{ display: 'flex', flex: 1, overflow: 'hidden', gap: '1px', background: '#2a2e39' }}>
          <div style={{ flex: 1, display: 'flex', flexDirection: 'column', overflow: 'hidden', background: '#131722' }}>
            {loading ? (
              <div style={{ flex: 1, display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#8b949e' }}>
                Chargement des données...
              </div>
            ) : data ? (
              <>
                <Chart candles={data.data} />
                <Indicators candles={data.data} />
              </>
            ) : (
              <div style={{ flex: 1, display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#f23645' }}>
                Aucune donnée pour {ticker} — lance le DAG Airflow
              </div>
            )}
          </div>
          <Signal ticker={ticker} data={data} />
        </div>
      </div>
    </div>
  )
}
