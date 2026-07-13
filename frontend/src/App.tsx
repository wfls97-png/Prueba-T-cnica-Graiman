import { useState } from 'react'
import { ComparePage } from './pages/ComparePage'
import { EditPage } from './pages/EditPage'
import { HistoryPage } from './pages/HistoryPage'
import { SearchPage } from './pages/SearchPage'
import { GraimanLogo } from './components/GraimanLogo'
import { API_BASE_URL } from './api/client'
import './index.css'

type TabId = 'search' | 'compare' | 'history' | 'edit'

const TABS: { id: TabId; label: string; icon?: string }[] = [
  { id: 'search', label: 'Consulta', icon: 'ph-magnifying-glass' },
  { id: 'compare', label: 'Comparar', icon: 'ph-git-diff' },
  { id: 'history', label: 'Historial', icon: 'ph-clock-counter-clockwise' },
  { id: 'edit', label: 'Editar', icon: 'ph-pencil-simple' },
]

export default function App() {
  const [tab, setTab] = useState<TabId>('search')

  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="brand">
          <GraimanLogo className="brand__logo" />
          <div>
            <h1>Panel de Riesgo de Proveedores</h1>
            <p>Filtro logístico, geopolítico y financiero por país de origen</p>
          </div>
        </div>

        <div className="api-chip">
          <span className="api-chip__dot" aria-hidden />
          <span className="api-chip__label">API: {API_BASE_URL}</span>
        </div>
      </header>

      <nav className="tabs" aria-label="Secciones del panel">
        {TABS.map((item) => (
          <button
            key={item.id}
            type="button"
            className={tab === item.id ? 'tabs__item is-active' : 'tabs__item'}
            onClick={() => setTab(item.id)}
          >
            {item.icon ? <i className={`ph ${item.icon}`} aria-hidden /> : null}
            {item.label}
          </button>
        ))}
      </nav>

      <main className="main">
        {tab === 'search' ? <SearchPage /> : null}
        {tab === 'compare' ? <ComparePage /> : null}
        {tab === 'history' ? <HistoryPage /> : null}
        {tab === 'edit' ? <EditPage /> : null}
      </main>
    </div>
  )
}
