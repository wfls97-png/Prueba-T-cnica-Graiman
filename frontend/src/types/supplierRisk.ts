export type RiskLevel = 'low' | 'medium' | 'high'

export interface RiskFactor {
  points: number
  applied: boolean
  rule?: string
  explanation?: string
  [key: string]: unknown
}

export interface RiskBreakdown {
  summary?: string
  score_total?: number
  score_level?: string
  factors?: Record<string, RiskFactor>
  inputs?: Record<string, unknown>
}

export interface SupplierRisk {
  country_iso: string
  country_iso3: string
  country_name: string
  score_total: number
  score_level: RiskLevel
  consulted_at: string
  updated_at: string | null
  region: string | null
  subregion: string | null
  capital: string | null
  landlocked: boolean
  borders: string[]
  currencies: string[]
  political_stability: number | null
  political_stability_year: string | null
  fx_volatility_pct: number | null
  notes: string | null
  breakdown: RiskBreakdown
}

export interface CompareSupplierRisk {
  countries: SupplierRisk[]
}

export interface HistoryItem {
  country_iso: string
  country_name: string
  score_total: number
  score_level: RiskLevel
  consulted_at: string
  updated_at: string | null
}

export class ApiError extends Error {
  status: number

  constructor(message: string, status: number) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}
