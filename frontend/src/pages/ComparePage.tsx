import { useCallback, useId, useState, type FormEvent } from 'react'
import { compareSupplierRisk, listCountries, type CountryOption } from '../api/client'
import { ApiError } from '../types/supplierRisk'
import type { SupplierRisk } from '../types/supplierRisk'
import { CountrySelect } from '../components/CountrySelect'
import { ErrorBanner } from '../components/ErrorBanner'
import { LoadingState } from '../components/LoadingState'
import { RiskResultCard } from '../components/RiskResultCard'
import { CompareCharts } from '../components/charts/RiskCharts'

type Slot = {
  id: string
  country: CountryOption | null
}

const MIN_COUNTRIES = 2
const MAX_COUNTRIES = 10

function createSlot(country: CountryOption | null = null): Slot {
  return {
    id: crypto.randomUUID(),
    country,
  }
}

export function ComparePage() {
  const formId = useId()
  const [slots, setSlots] = useState<Slot[]>(() => [createSlot(), createSlot()])
  const [results, setResults] = useState<SupplierRisk[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const updateSlot = useCallback((id: string, country: CountryOption | null) => {
    setSlots((prev) => prev.map((slot) => (slot.id === id ? { ...slot, country } : slot)))
  }, [])

  function addSlot() {
    setSlots((prev) => (prev.length >= MAX_COUNTRIES ? prev : [...prev, createSlot()]))
  }

  function removeSlot(id: string) {
    setSlots((prev) => (prev.length <= MIN_COUNTRIES ? prev : prev.filter((slot) => slot.id !== id)))
  }

  async function handleCompare(event: FormEvent) {
    event.preventDefault()

    // Snapshot confirmed countries; also recover typed names from the DOM inputs
    // in case a slot still shows text without a committed catalog value.
    const form = event.currentTarget as HTMLFormElement
    const inputs = Array.from(form.querySelectorAll<HTMLInputElement>('input[id]'))
    const drafts = inputs.map((input) => input.value.trim()).filter(Boolean)

    let selected = slots
      .map((slot) => slot.country)
      .filter((country): country is CountryOption => Boolean(country))

    if (selected.length < drafts.length) {
      const missingDrafts = drafts.filter(
        (draft) =>
          !selected.some(
            (country) =>
              country.name.toLowerCase() === draft.toLowerCase() ||
              country.iso2.toLowerCase() === draft.toLowerCase() ||
              country.iso3.toLowerCase() === draft.toLowerCase(),
          ),
      )

      for (const draft of missingDrafts) {
        try {
          const data = await listCountries(draft, 10)
          const match =
            data.countries.find(
              (c) =>
                c.name.toLowerCase() === draft.toLowerCase() ||
                c.iso2.toLowerCase() === draft.toLowerCase() ||
                c.iso3.toLowerCase() === draft.toLowerCase(),
            ) ?? data.countries[0]
          if (match) selected = [...selected, match]
        } catch {
          // Ignore lookup errors; validation below will report missing countries.
        }
      }
    }

    const isoList = selected.map((country) => country.iso2)
    const unique = [...new Set(isoList)]

    if (unique.length < MIN_COUNTRIES || unique.length > MAX_COUNTRIES) {
      setError(
        `Selecciona entre ${MIN_COUNTRIES} y ${MAX_COUNTRIES} países del listado. Confirmados: ${unique.length}.`,
      )
      return
    }

    setLoading(true)
    setError(null)
    try {
      const data = await compareSupplierRisk(unique)
      const countries = data.countries ?? []
      setResults(countries)
      if (countries.length < unique.length) {
        setError(
          `Solo se recibieron ${countries.length} de ${unique.length} países. Intenta de nuevo.`,
        )
      }
    } catch (err) {
      setResults([])
      setError(err instanceof ApiError ? err.message : 'No se pudo comparar los países.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <section className="panel">
      <div className="panel__toolbar">
        <header className="panel__header" style={{ padding: 0 }}>
          <p className="eyebrow">Comparación</p>
          <h2>Comparar proveedores por país</h2>
          <p className="lede">
            Elige de {MIN_COUNTRIES} a {MAX_COUNTRIES} orígenes con el catálogo y visualiza
            scores y factores en gráficos.
          </p>
        </header>

        <form id={formId} className="compare-form" onSubmit={handleCompare}>
          <div className="compare-form__slots">
            {slots.map((slot, index) => (
              <div key={slot.id} className="compare-slot">
                <CountrySelect
                  label={`País ${index + 1}`}
                  value={slot.country}
                  onChange={(next) => updateSlot(slot.id, next)}
                />
                {slots.length > MIN_COUNTRIES ? (
                  <button
                    type="button"
                    className="btn btn--ghost"
                    onClick={() => removeSlot(slot.id)}
                  >
                    Quitar
                  </button>
                ) : null}
              </div>
            ))}
          </div>

          <div className="compare-form__actions">
            <button
              type="button"
              className="btn btn--ghost"
              onClick={addSlot}
              disabled={slots.length >= MAX_COUNTRIES}
            >
              <i className="ph ph-plus" aria-hidden />
              Agregar país ({slots.length}/{MAX_COUNTRIES})
            </button>
            <button type="submit" className="btn btn--primary" disabled={loading}>
              {loading ? (
                <>
                  <i className="ph ph-spinner" aria-hidden />
                  Comparando…
                </>
              ) : (
                <>
                  <i className="ph ph-git-diff" aria-hidden />
                  Comparar
                </>
              )}
            </button>
          </div>
        </form>

        {error ? <ErrorBanner message={error} onDismiss={() => setError(null)} /> : null}
      </div>

      <div className="panel__body">
        {loading ? <LoadingState label="Comparando países…" /> : null}

        {!loading && results.length > 0 ? (
          <>
            <CompareCharts countries={results} />
            <div className="compare-grid">
              {results.map((risk) => (
                <RiskResultCard key={risk.country_iso} risk={risk} />
              ))}
            </div>
          </>
        ) : null}

        {!loading && results.length === 0 ? (
          <div className="empty-state">
            <h3>Sin comparación</h3>
            <p>Selecciona al menos dos países y pulsa Comparar.</p>
          </div>
        ) : null}
      </div>
    </section>
  )
}
