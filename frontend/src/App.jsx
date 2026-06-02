import { useState } from 'react'
import Sidebar from './components/Sidebar'
import Chart from './components/Chart'
import Signal from './components/Signal'
import Indicators from './components/Indicators'
import Header from './components/Header'

export default function App() {
  const [ticker, setTicker] = useState('QQQ')

  return (
    <div style={{ display: 'flex', height: '100vh', overflow: 'hidden' }}>
      <Sidebar ticker={ticker} setTicker={setTicker} />
      <div style={{ flex: 1, display: 'flex', flexDirection: 'column', overflow: 'hidden' }}>
        <Header ticker={ticker} />
        <div style={{ display: 'flex', flex: 1, overflow: 'hidden', gap: '1px', background: '#2a2e39' }}>
          <div style={{ flex: 1, display: 'flex', flexDirection: 'column', overflow: 'hidden', background: '#131722' }}>
            <Chart ticker={ticker} />
            <Indicators ticker={ticker} />
          </div>
          <Signal ticker={ticker} />
        </div>
      </div>
    </div>
  )
}
