import type {
  CompareSupplierRisk,
  HistoryItem,
  SupplierRisk,
} from '../types/supplierRisk'
import { ApiError } from '../types/supplierRisk'

export interface CountryOption {
  name: string
  iso2: string
  iso3: string
}

export interface CountryListResponse {
  countries: CountryOption[]
  total: number
}

export interface UpdateSupplierRiskPayload {
  notes?: string | null
  score_total?: number
  score_level?: 'low' | 'medium' | 'high'
  capital?: string | null
  region?: string | null
  subregion?: string | null
  landlocked?: boolean
  currencies?: string[]
}

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000'

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let response: Response
  try {
    response = await fetch(`${API_BASE_URL}${path}`, {
      ...init,
      headers: {
        Accept: 'application/json',
        ...(init?.body ? { 'Content-Type': 'application/json' } : {}),
        ...init?.headers,
      },
    })
  } catch {
    throw new ApiError(
      'No se pudo conectar con el backend. Verifica que la API esté en ejecución.',
      0,
    )
  }

  let payload: unknown = null
  const text = await response.text()
  if (text) {
    try {
      payload = JSON.parse(text)
    } catch {
      payload = { detail: text }
    }
  }

  if (!response.ok) {
    const detail =
      typeof payload === 'object' &&
      payload !== null &&
      'detail' in payload &&
      typeof (payload as { detail: unknown }).detail === 'string'
        ? (payload as { detail: string }).detail
        : `Error HTTP ${response.status}`
    throw new ApiError(detail, response.status)
  }

  return payload as T
}

export function listCountries(q = '', limit = 30): Promise<CountryListResponse> {
  const params = new URLSearchParams()
  if (q.trim()) params.set('q', q.trim())
  params.set('limit', String(limit))
  return request(`/countries?${params.toString()}`)
}

export function getSupplierRisk(country: string): Promise<SupplierRisk> {
  return request(`/supplier-risk/${encodeURIComponent(country.trim())}`)
}

export function compareSupplierRisk(countries: string[]): Promise<CompareSupplierRisk> {
  const value = countries.map((c) => c.trim()).filter(Boolean).join(',')
  return request(`/supplier-risk/compare?countries=${encodeURIComponent(value)}`)
}

export function getHistory(): Promise<HistoryItem[]> {
  return request('/supplier-risk/history')
}

export function refreshSupplierRisk(country: string): Promise<SupplierRisk> {
  return request(`/supplier-risk/${encodeURIComponent(country.trim())}`, {
    method: 'PUT',
  })
}

export function updateSupplierRisk(
  iso: string,
  body: UpdateSupplierRiskPayload,
): Promise<SupplierRisk> {
  return request(`/supplier-risk/${encodeURIComponent(iso.trim())}`, {
    method: 'PATCH',
    body: JSON.stringify(body),
  })
}

export function updateNotes(iso: string, notes: string | null): Promise<SupplierRisk> {
  return updateSupplierRisk(iso, { notes })
}

export function deleteRecord(iso: string): Promise<{ message: string }> {
  return request(`/supplier-risk/${encodeURIComponent(iso.trim())}`, {
    method: 'DELETE',
  })
}

export { API_BASE_URL }
