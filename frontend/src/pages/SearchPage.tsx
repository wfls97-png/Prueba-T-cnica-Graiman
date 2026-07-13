import { useState, type FormEvent } from 'react'
import {
  getSupplierRisk,
  refreshSupplierRisk,
  updateNotes,
  type CountryOption,
} from '../api/client'
import { ApiError } from '../types/supplierRisk'
import type { SupplierRisk } from '../types/supplierRisk'
import { CountrySelect } from '../components/CountrySelect'
import { ErrorBanner } from '../components/ErrorBanner'
import { LoadingState } from '../components/LoadingState'
import { RiskResultCard } from '../components/RiskResultCard'
import { FactorBreakdownChart } from '../components/charts/RiskCharts'
import { Toast } from '../components/Toast'

export function SearchPage() {
  const [selected, setSelected] = useState<CountryOption | null>({
    name: 'Ecuador',
    iso2: 'EC',
    iso3: 'ECU',
  })
  const [result, setResult] = useState<SupplierRisk | null>(null)
  const [notes, setNotes] = useState('')
  const [loading, setLoading] = useState(false)
  const [refreshing, setRefreshing] = useState(false)
  const [savingNotes, setSavingNotes] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [toast, setToast] = useState<{ title: string; message: string } | null>(null)

  async function handleSearch(event: FormEvent) {
    event.preventDefault()
    if (!selected) {
      setError('Selecciona un país del listado.')
      return
    }
    setLoading(true)
    setError(null)
    try {
      const data = await getSupplierRisk(selected.iso2)
      setResult(data)
      setNotes(data.notes ?? '')
    } catch (err) {
      setResult(null)
      setError(err instanceof ApiError ? err.message : 'No se pudo consultar el país.')
    } finally {
      setLoading(false)
    }
  }

  async function handleRefresh() {
    if (!result) return
    setRefreshing(true)
    setError(null)
    try {
      const data = await refreshSupplierRisk(result.country_iso)
      setResult(data)
      setNotes(data.notes ?? '')
      setToast({
        title: 'Datos actualizados',
        message: 'Consultado desde APIs externas y guardado en SQLite.',
      })
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'No se pudo actualizar el país.')
    } finally {
      setRefreshing(false)
    }
  }

  async function handleSaveNotes() {
    if (!result) return
    setSavingNotes(true)
    setError(null)
    try {
      const data = await updateNotes(result.country_iso, notes.trim() || null)
      setResult(data)
      setToast({
        title: 'Notas guardadas',
        message: 'La base de datos SQLite ha sido actualizada.',
      })
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'No se pudieron guardar las notas.')
    } finally {
      setSavingNotes(false)
    }
  }

  return (
    <section className="panel">
      <div className="panel__toolbar">
        <header className="panel__header" style={{ padding: 0 }}>
          <p className="eyebrow">Consulta</p>
          <h2>Buscar riesgo por país</h2>
          <p className="lede">
            Selecciona un país disponible, consulta el score y visualiza el desglose con gráficos.
          </p>
        </header>

        <form className="search-form" onSubmit={handleSearch}>
          <CountrySelect
            label="País"
            value={selected}
            onChange={setSelected}
            placeholder="Ej. Ecuador, Colombia, Vietnam"
          />
          <button type="submit" className="btn btn--primary" disabled={loading || !selected}>
            {loading ? (
              <>
                <i className="ph ph-spinner" aria-hidden />
                Consultando…
              </>
            ) : (
              <>
                <i className="ph ph-magnifying-glass" aria-hidden />
                Consultar
              </>
            )}
          </button>
        </form>

        {error ? <ErrorBanner message={error} onDismiss={() => setError(null)} /> : null}
      </div>

      <div className="panel__body">
        {loading ? <LoadingState label="Consultando APIs y base local…" /> : null}

        {!loading && result ? (
          <>
            <FactorBreakdownChart risk={result} />
            <RiskResultCard
              risk={result}
              actions={
                <>
                  <button
                    type="button"
                    className="btn btn--secondary"
                    onClick={handleRefresh}
                    disabled={refreshing}
                  >
                    <i className="ph ph-arrows-clockwise" aria-hidden />
                    {refreshing ? 'Actualizando…' : 'Actualizar desde APIs'}
                  </button>
                  <div className="notes-form">
                    <label htmlFor="notes">
                      Notas locales
                      <textarea
                        id="notes"
                        rows={2}
                        value={notes}
                        onChange={(e) => setNotes(e.target.value)}
                        placeholder="Observaciones de Compras…"
                      />
                    </label>
                    <button
                      type="button"
                      className="btn btn--ghost"
                      onClick={handleSaveNotes}
                      disabled={savingNotes}
                    >
                      <i className="ph ph-floppy-disk" aria-hidden />
                      {savingNotes ? 'Guardando…' : 'Guardar notas'}
                    </button>
                  </div>
                </>
              }
            />
          </>
        ) : null}

        {!loading && !result ? (
          <div className="empty-state">
            <h3>Sin consulta aún</h3>
            <p>Elige un país y pulsa Consultar para ver el score de riesgo.</p>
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
