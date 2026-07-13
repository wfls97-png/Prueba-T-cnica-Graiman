import { useCallback, useEffect, useMemo, useState, type FormEvent } from 'react'
import {
  getHistory,
  getSupplierRisk,
  updateSupplierRisk,
  type UpdateSupplierRiskPayload,
} from '../api/client'
import { ApiError } from '../types/supplierRisk'
import type { HistoryItem, SupplierRisk } from '../types/supplierRisk'
import { ErrorBanner } from '../components/ErrorBanner'
import { LoadingState } from '../components/LoadingState'
import { RiskResultCard } from '../components/RiskResultCard'
import { Toast } from '../components/Toast'

type EditableField =
  | 'notes'
  | 'score_total'
  | 'score_level'
  | 'capital'
  | 'region'
  | 'subregion'
  | 'landlocked'
  | 'currencies'

const FIELD_OPTIONS: { id: EditableField; label: string }[] = [
  { id: 'notes', label: 'Notas' },
  { id: 'score_total', label: 'Score total' },
  { id: 'score_level', label: 'Nivel de riesgo' },
  { id: 'capital', label: 'Capital' },
  { id: 'region', label: 'Región' },
  { id: 'subregion', label: 'Subregión' },
  { id: 'landlocked', label: 'Sin salida al mar' },
  { id: 'currencies', label: 'Monedas (separadas por coma)' },
]

export function EditPage() {
  const [history, setHistory] = useState<HistoryItem[]>([])
  const [iso, setIso] = useState('')
  const [field, setField] = useState<EditableField>('notes')
  const [value, setValue] = useState('')
  const [current, setCurrent] = useState<SupplierRisk | null>(null)
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [toastVisible, setToastVisible] = useState(false)

  const loadHistory = useCallback(async () => {
    setLoading(true)
    setError(null)
    try {
      const data = await getHistory()
      setHistory(data)
      setIso((currentIso) => currentIso || (data[0]?.country_iso ?? ''))
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'No se pudo cargar el historial.')
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    void loadHistory()
  }, [loadHistory])

  useEffect(() => {
    if (!iso) {
      setCurrent(null)
      return
    }
    let cancelled = false
    ;(async () => {
      try {
        const data = await getSupplierRisk(iso)
        if (!cancelled) {
          setCurrent(data)
          hydrateValue(field, data)
        }
      } catch (err) {
        if (!cancelled) {
          setCurrent(null)
          setError(err instanceof ApiError ? err.message : 'No se pudo cargar el país.')
        }
      }
    })()
    return () => {
      cancelled = true
    }
  }, [iso, field])

  function hydrateValue(nextField: EditableField, risk: SupplierRisk) {
    switch (nextField) {
      case 'notes':
        setValue(risk.notes ?? '')
        break
      case 'score_total':
        setValue(String(risk.score_total))
        break
      case 'score_level':
        setValue(risk.score_level)
        break
      case 'capital':
        setValue(risk.capital ?? '')
        break
      case 'region':
        setValue(risk.region ?? '')
        break
      case 'subregion':
        setValue(risk.subregion ?? '')
        break
      case 'landlocked':
        setValue(risk.landlocked ? 'true' : 'false')
        break
      case 'currencies':
        setValue(risk.currencies.join(', '))
        break
    }
  }

  const fieldLabel = useMemo(
    () => FIELD_OPTIONS.find((item) => item.id === field)?.label ?? field,
    [field],
  )

  async function handleSubmit(event: FormEvent) {
    event.preventDefault()
    if (!iso) {
      setError('Selecciona un país del historial.')
      return
    }

    const payload: UpdateSupplierRiskPayload = {}
    try {
      switch (field) {
        case 'notes':
          payload.notes = value.trim() || null
          break
        case 'score_total': {
          const total = Number(value)
          if (Number.isNaN(total)) throw new Error('Score total inválido')
          payload.score_total = total
          break
        }
        case 'score_level':
          if (!['low', 'medium', 'high'].includes(value)) {
            throw new Error('Nivel debe ser low, medium o high')
          }
          payload.score_level = value as 'low' | 'medium' | 'high'
          break
        case 'capital':
          payload.capital = value.trim() || null
          break
        case 'region':
          payload.region = value.trim() || null
          break
        case 'subregion':
          payload.subregion = value.trim() || null
          break
        case 'landlocked':
          payload.landlocked = value === 'true'
          break
        case 'currencies':
          payload.currencies = value
            .split(',')
            .map((item) => item.trim().toUpperCase())
            .filter(Boolean)
          break
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Valor inválido')
      return
    }

    setSaving(true)
    setError(null)
    try {
      const updated = await updateSupplierRisk(iso, payload)
      setCurrent(updated)
      setToastVisible(true)
      await loadHistory()
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'No se pudo guardar el cambio.')
    } finally {
      setSaving(false)
    }
  }

  return (
    <section className="panel">
      <div className="panel__toolbar">
        <header className="panel__header" style={{ padding: 0 }}>
          <p className="eyebrow">Edición</p>
          <h2>Modificar datos locales</h2>
          <p className="lede">
            Selecciona un país ya consultado, elige el campo y guarda el cambio en SQLite.
          </p>
        </header>

        {error ? <ErrorBanner message={error} onDismiss={() => setError(null)} /> : null}

        {loading ? <LoadingState label="Cargando historial…" /> : null}

        {!loading && history.length === 0 ? (
          <div className="empty-state">
            <h3>Sin registros locales</h3>
            <p>Primero consulta un país en la pestaña Consulta para poder editarlo aquí.</p>
          </div>
        ) : null}

        {!loading && history.length > 0 ? (
          <form className="edit-form" onSubmit={handleSubmit}>
            <label>
              País (historial)
              <select value={iso} onChange={(e) => setIso(e.target.value)}>
                {history.map((item) => (
                  <option key={item.country_iso} value={item.country_iso}>
                    {item.country_name} ({item.country_iso})
                  </option>
                ))}
              </select>
            </label>

            <label>
              Campo a modificar
              <select
                value={field}
                onChange={(e) => {
                  const next = e.target.value as EditableField
                  setField(next)
                  if (current) hydrateValue(next, current)
                }}
              >
                {FIELD_OPTIONS.map((item) => (
                  <option key={item.id} value={item.id}>
                    {item.label}
                  </option>
                ))}
              </select>
            </label>

            <label>
              Nuevo valor
              {field === 'landlocked' ? (
                <select value={value} onChange={(e) => setValue(e.target.value)}>
                  <option value="true">Sí</option>
                  <option value="false">No</option>
                </select>
              ) : field === 'score_level' ? (
                <select value={value} onChange={(e) => setValue(e.target.value)}>
                  <option value="low">Bajo (low)</option>
                  <option value="medium">Medio (medium)</option>
                  <option value="high">Alto (high)</option>
                </select>
              ) : field === 'notes' ? (
                <input
                  value={value}
                  onChange={(e) => setValue(e.target.value)}
                  placeholder="Escriba el valor…"
                />
              ) : (
                <input
                  value={value}
                  onChange={(e) => setValue(e.target.value)}
                  placeholder="Escriba el valor…"
                />
              )}
            </label>

            <button type="submit" className="btn btn--primary" disabled={saving || !iso}>
              {saving ? (
                <>
                  <i className="ph ph-spinner" aria-hidden />
                  Guardando…
                </>
              ) : (
                <>
                  <i className="ph ph-floppy-disk" aria-hidden />
                  Guardar cambio
                </>
              )}
            </button>
          </form>
        ) : null}
      </div>

      {current ? (
        <div className="panel__body">
          <RiskResultCard risk={current} />
        </div>
      ) : null}

      <Toast
        visible={toastVisible}
        title="Cambios guardados"
        message={`Campo "${fieldLabel}" actualizado en SQLite.`}
        onClose={() => setToastVisible(false)}
      />
    </section>
  )
}
