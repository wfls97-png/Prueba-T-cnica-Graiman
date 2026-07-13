import type { RiskLevel } from '../types/supplierRisk'
import { levelLabel } from '../utils/format'

interface RiskBadgeProps {
  level: RiskLevel | string
  score?: number
}

export function RiskBadge({ level, score }: RiskBadgeProps) {
  return (
    <span className={`risk-badge risk-badge--${level}`}>
      <span className="risk-badge__dot" aria-hidden />
      {typeof score === 'number' ? (
        <span>
          {score} {levelLabel(level)}
        </span>
      ) : (
        levelLabel(level)
      )}
    </span>
  )
}
