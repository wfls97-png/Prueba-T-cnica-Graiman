import { useCallback, useEffect, useState } from 'react'
import {
  deleteRecord,
  getHistory,
  refreshSupplierRisk,
} from '../api/client'
import { ApiError } from '../types/supplierRisk'
import type { HistoryItem } from '../types/supplierRisk'
import { ErrorBanner } from '../components/ErrorBanner'
import { LoadingState } from '../components/LoadingState'
import { RiskBadge } from '../components/RiskBadge'
import { Toast } from '../components/Toast'
import { formatDate } from '../utils/format'

export function HistoryPage() {
  const [items, setItems] = useState<HistoryItem[]>([])
  const [loading, setLoading] = useState(true)
  const [busyIso, setBusyIso] = useState<string | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [toast, setToast] = useState<{ title: string; message: string } | null>(null)

  const loadHistory = useCallback(async () => {
    setLoading(true)
    setError(null)
    try {
      const data = await getHistory()
      setItems(data)
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'No se pudo cargar el historial.')
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    void loadHistory()
  }, [loadHistory])

  async function handleRefresh(item: HistoryItem) {
    setBusyIso(item.country_iso)
    setError(null)
    try {
      await refreshSupplierRisk(item.country_iso)
      setToast({
        title: 'Registro actualizado',
        message: `${item.country_name} refrescado desde las APIs externas.`,
      })
      await loadHistory()
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'No se pudo actualizar el registro.')
    } finally {
      setBusyIso(null)
    }
  }

  async function handleDelete(item: HistoryItem) {
    const confirmed = window.confirm(
      `¿Eliminar el registro local de ${item.country_name} (${item.country_iso})?`,
    )
    if (!confirmed) return

    setBusyIso(item.country_iso)
    setError(null)
    try {
      const response = await deleteRecord(item.country_iso)
      setToast({
        title: 'Registro eliminado',
        message: response.message,
      })
      await loadHistory()
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'No se pudo eliminar el registro.')
    } finally {
      setBusyIso(null)
    }
  }

  return (
    <section className="panel">
      <div className="panel__toolbar">
        <header className="panel__header panel__header--row" style={{ padding: 0 }}>
          <div>
            <p className="eyebrow">Persistencia</p>
            <h2>Historial de consultas</h2>
            <p className="lede">
              Países ya guardados en SQLite. Puedes refrescar desde APIs o eliminar registros.
            </p>
          </div>
          <button type="button" className="btn btn--secondary" onClick={() => void loadHistory()}>
            <i className="ph ph-arrows-clockwise" aria-hidden />
            Recargar
          </button>
        </header>

        {error ? <ErrorBanner message={error} onDismiss={() => setError(null)} /> : null}
      </div>

      <div className="panel__body">
        {loading ? <LoadingState label="Cargando historial local…" /> : null}

        {!loading && items.length === 0 ? (
          <div className="empty-state">
            <h3>Sin consultas aún</h3>
            <p>Busca un país en la pestaña Consulta para empezar a llenar el historial.</p>
          </div>
        ) : null}

        {!loading && items.length > 0 ? (
          <div className="table-wrap">
            <table className="data-table history-table">
              <thead>
                <tr>
                  <th>País</th>
                  <th>ISO</th>
                  <th>Score</th>
                  <th>Consultado</th>
                  <th>Actualizado</th>
                  <th>Acciones</th>
                </tr>
              </thead>
              <tbody>
                {items.map((item) => {
                  const busy = busyIso === item.country_iso
                  return (
                    <tr key={item.country_iso}>
                      <td>
                        <strong>{item.country_name}</strong>
                      </td>
                      <td>{item.country_iso}</td>
                      <td>
                        <RiskBadge level={item.score_level} score={item.score_total} />
                      </td>
                      <td>{formatDate(item.consulted_at)}</td>
                      <td>{formatDate(item.updated_at)}</td>
                      <td>
                        <div className="row-actions">
                          <button
                            type="button"
                            className="btn btn--ghost"
                            disabled={busy}
                            onClick={() => void handleRefresh(item)}
                          >
                            {busy ? '…' : 'Actualizar'}
                          </button>
                          <button
                            type="button"
                            className="btn btn--danger"
                            disabled={busy}
                            onClick={() => void handleDelete(item)}
                          >
                            Eliminar
                          </button>
                        </div>
                      </td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
          </div>
        ) : null}
      </div>

      <Toast
        visible={Boolean(toast)}
        title={toast?.title ?? ''}
        message={toast?.message}
        onClose={() => setToast(null)}
      />
    </section>
  )
}
