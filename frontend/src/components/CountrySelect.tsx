import { useEffect, useId, useRef, useState } from 'react'
import { listCountries, type CountryOption } from '../api/client'
import { ApiError } from '../types/supplierRisk'

interface CountrySelectProps {
  label: string
  value: CountryOption | null
  onChange: (value: CountryOption | null) => void
  placeholder?: string
}

function findExactMatch(query: string, options: CountryOption[]): CountryOption | null {
  const q = query.trim().toLowerCase()
  if (!q) return null
  return (
    options.find(
      (option) =>
        option.name.toLowerCase() === q ||
        option.iso2.toLowerCase() === q ||
        option.iso3.toLowerCase() === q,
    ) ?? null
  )
}

export function CountrySelect({
  label,
  value,
  onChange,
  placeholder = 'Buscar país…',
}: CountrySelectProps) {
  const id = useId()
  const rootRef = useRef<HTMLDivElement>(null)
  const onChangeRef = useRef(onChange)
  const [query, setQuery] = useState(value?.name ?? '')
  const [options, setOptions] = useState<CountryOption[]>([])
  const [open, setOpen] = useState(false)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  onChangeRef.current = onChange

  useEffect(() => {
    setQuery(value?.name ?? '')
  }, [value])

  useEffect(() => {
    const handlePointerDown = (event: MouseEvent) => {
      if (!rootRef.current?.contains(event.target as Node)) {
        setOpen(false)
      }
    }
    document.addEventListener('mousedown', handlePointerDown)
    return () => document.removeEventListener('mousedown', handlePointerDown)
  }, [])

  useEffect(() => {
    let cancelled = false
    const timer = window.setTimeout(async () => {
      setLoading(true)
      setError(null)
      try {
        const data = await listCountries(query, 30)
        if (cancelled) return
        setOptions(data.countries)
        // If the user typed the full name/ISO but didn't click the list, commit it.
        if (!value) {
          const match = findExactMatch(query, data.countries)
          if (match) {
            onChangeRef.current(match)
            setQuery(match.name)
            setOpen(false)
          }
        }
      } catch (err) {
        if (!cancelled) {
          setOptions([])
          setError(err instanceof ApiError ? err.message : 'No se pudo cargar países')
        }
      } finally {
        if (!cancelled) setLoading(false)
      }
    }, 250)

    return () => {
      cancelled = true
      window.clearTimeout(timer)
    }
  }, [query, value])

  function selectOption(option: CountryOption) {
    onChange(option)
    setQuery(option.name)
    setOpen(false)
  }

  return (
    <div className="country-select" ref={rootRef}>
      <label htmlFor={id}>{label}</label>
      <div className="country-select__control">
        <input
          id={id}
          value={query}
          placeholder={placeholder}
          autoComplete="off"
          onFocus={() => setOpen(true)}
          onKeyDown={(e) => {
            if (e.key === 'Enter') {
              e.preventDefault()
              const match = findExactMatch(query, options) ?? options[0]
              if (match) selectOption(match)
            }
          }}
          onChange={(e) => {
            setQuery(e.target.value)
            setOpen(true)
            if (value && e.target.value !== value.name) onChange(null)
          }}
        />
        {value ? (
          <button
            type="button"
            className="btn btn--ghost country-select__clear"
            onClick={() => {
              onChange(null)
              setQuery('')
              setOpen(true)
            }}
          >
            Limpiar
          </button>
        ) : null}
      </div>

      {open ? (
        <ul className="country-select__menu" role="listbox">
          {loading ? <li className="country-select__hint">Buscando…</li> : null}
          {error ? <li className="country-select__hint country-select__hint--error">{error}</li> : null}
          {!loading && !error && options.length === 0 ? (
            <li className="country-select__hint">Sin resultados</li>
          ) : null}
          {options.map((option) => (
            <li key={option.iso2}>
              <button
                type="button"
                onMouseDown={(e) => {
                  e.preventDefault()
                  selectOption(option)
                }}
              >
                <strong>{option.name}</strong>
                <span>
                  {option.iso2} · {option.iso3}
                </span>
              </button>
            </li>
          ))}
        </ul>
      ) : null}
    </div>
  )
}
