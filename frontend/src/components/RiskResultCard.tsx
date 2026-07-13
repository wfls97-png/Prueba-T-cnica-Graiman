import type { ReactNode } from 'react'
import type { SupplierRisk } from '../types/supplierRisk'
import { formatDate } from '../utils/format'
import { RiskBadge } from './RiskBadge'

interface RiskResultCardProps {
  risk: SupplierRisk
  actions?: ReactNode
}

const FACTOR_ICONS: Record<string, string> = {
  landlocked: 'ph-anchor-simple',
  few_borders: 'ph-map-trifold',
  geopolitical_tension: 'ph-globe-hemisphere-west',
  fx_volatility: 'ph-chart-line-down',
}

function pointsClass(points: number): string {
  if (points <= 0) return 'points-pos'
  if (points === 1) return 'points-mid'
  return 'points-high'
}

export function RiskResultCard({ risk, actions }: RiskResultCardProps) {
  const factors = risk.breakdown?.factors ?? {}
  const entries = Object.entries(factors)

  return (
    <article className="risk-card">
      <header className="risk-card__header">
        <div>
          <span className="risk-card__iso">
            {risk.country_iso} - {risk.country_iso3}
          </span>
          <h3>{risk.country_name}</h3>
          <p className="risk-card__meta">
            <i className="ph ph-clock" aria-hidden />
            Consulta: {formatDate(risk.consulted_at)}
            {risk.updated_at ? (
              <>
                <span aria-hidden>•</span>
                Actualizado: {formatDate(risk.updated_at)}
              </>
            ) : null}
          </p>
        </div>
        <RiskBadge level={risk.score_level} score={risk.score_total} />
      </header>

      {risk.breakdown?.summary ? (
        <p className="breakdown__summary">
          <i className="ph ph-math-operations" aria-hidden />
          <span>{risk.breakdown.summary}</span>
        </p>
      ) : null}

      <div className="meta-grid">
        <div>
          <span className="meta-grid__label">Capital</span>
          <p className="meta-grid__value">{risk.capital ?? '—'}</p>
        </div>
        <div>
          <span className="meta-grid__label">Región</span>
          <p className="meta-grid__value">{risk.region ?? '—'}</p>
        </div>
        <div>
          <span className="meta-grid__label">Sin costa</span>
          <p className="meta-grid__value">
            {risk.landlocked ? (
              'Sí'
            ) : (
              <>
                No <i className="ph-fill ph-check-circle" style={{ color: '#10b981' }} aria-hidden />
              </>
            )}
          </p>
        </div>
        <div>
          <span className="meta-grid__label">Fronteras</span>
          <p className="meta-grid__value">{risk.borders.length || 0}</p>
        </div>
        <div>
          <span className="meta-grid__label">Moneda</span>
          <p className="meta-grid__value">
            {risk.currencies.length > 0 ? (
              risk.currencies.map((code) => (
                <span key={code} className="currency-chip">
                  {code}
                </span>
              ))
            ) : (
              '—'
            )}
          </p>
        </div>
        <div>
          <span className="meta-grid__label">Estabilidad Política</span>
          <p className="meta-grid__value">
            {risk.political_stability != null ? (
              <>
                {risk.political_stability.toFixed(3)}{' '}
                {risk.political_stability_year ? (
                  <span className="muted">({risk.political_stability_year})</span>
                ) : null}
              </>
            ) : (
              '—'
            )}
          </p>
        </div>
        <div>
          <span className="meta-grid__label">Volatilidad FX</span>
          <p className={`meta-grid__value ${risk.fx_volatility_pct != null && risk.fx_volatility_pct < 5 ? 'fx-ok' : ''}`}>
            {risk.fx_volatility_pct != null ? `${risk.fx_volatility_pct.toFixed(2)}%` : '—'}
          </p>
        </div>
      </div>

      {risk.notes ? (
        <div style={{ marginBottom: '1.5rem' }}>
          <span className="meta-grid__label">Notas</span>
          <p className="notes-chip">{risk.notes}</p>
        </div>
      ) : null}

      {entries.length > 0 ? (
        <div className="table-wrap">
          <table className="data-table">
            <thead>
              <tr>
                <th style={{ width: '25%' }}>Factor</th>
                <th style={{ width: '16%' }}>Puntos</th>
                <th>Detalle</th>
              </tr>
            </thead>
            <tbody>
              {entries.map(([key, factor]) => (
                <tr key={key}>
                  <td>
                    <span className="factor-cell">
                      <i
                        className={`ph ${FACTOR_ICONS[key] ?? 'ph-dot-outline'}`}
                        aria-hidden
                      />
                      {key.replaceAll('_', ' ')}
                    </span>
                  </td>
                  <td>
                    <span className={pointsClass(factor.points)}>+{factor.points}</span>
                  </td>
                  <td>{factor.explanation ?? factor.rule ?? '—'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : null}

      {actions ? <footer className="risk-card__actions">{actions}</footer> : null}
    </article>
  )
}
