import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Pie,
  PieChart,
  PolarAngleAxis,
  PolarGrid,
  PolarRadiusAxis,
  Radar,
  RadarChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import type { SupplierRisk } from '../../types/supplierRisk'

const COLORS = [
  '#00787a',
  '#1e293b',
  '#c45c26',
  '#06baba',
  '#045f61',
  '#2f6b4f',
  '#475569',
  '#b85c38',
  '#3d7ea6',
  '#64748b',
]

function factorPoints(risk: SupplierRisk, key: string): number {
  const factor = risk.breakdown?.factors?.[key]
  return typeof factor?.points === 'number' ? factor.points : 0
}

interface CompareChartsProps {
  countries: SupplierRisk[]
}

export function CompareCharts({ countries }: CompareChartsProps) {
  const scoreData = countries.map((c) => ({
    name: c.country_iso,
    fullName: c.country_name,
    score: c.score_total,
  }))

  const factorKeys = ['landlocked', 'few_borders', 'geopolitical_tension', 'fx_volatility'] as const
  const radarData = factorKeys.map((key) => {
    const row: Record<string, string | number> = { factor: key.replaceAll('_', ' ') }
    for (const c of countries) {
      row[c.country_iso] = factorPoints(c, key)
    }
    return row
  })

  const metricsData = countries.map((c) => ({
    name: c.country_iso,
    estabilidad: c.political_stability ?? 0,
    fx: c.fx_volatility_pct ?? 0,
  }))

  return (
    <div className="charts-grid">
      <article className="chart-card">
        <h4>Score total por país</h4>
        <div className="chart-card__body">
          <ResponsiveContainer width="100%" height={260}>
            <BarChart data={scoreData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#d7e0e2" />
              <XAxis dataKey="name" />
              <YAxis allowDecimals={false} />
              <Tooltip
                formatter={(value) => [value ?? 0, 'Score']}
                labelFormatter={(_, payload) =>
                  String(payload?.[0]?.payload?.fullName ?? '')
                }
              />
              <Bar dataKey="score" radius={[8, 8, 0, 0]}>
                {scoreData.map((_, index) => (
                  <Cell key={scoreData[index].name} fill={COLORS[index % COLORS.length]} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      </article>

      <article className="chart-card">
        <h4>Factores de riesgo</h4>
        <div className="chart-card__body">
          <ResponsiveContainer width="100%" height={280}>
            <RadarChart data={radarData}>
              <PolarGrid />
              <PolarAngleAxis dataKey="factor" tick={{ fontSize: 11 }} />
              <PolarRadiusAxis angle={30} domain={[0, 2]} />
              {countries.map((c, index) => (
                <Radar
                  key={c.country_iso}
                  name={c.country_name}
                  dataKey={c.country_iso}
                  stroke={COLORS[index % COLORS.length]}
                  fill={COLORS[index % COLORS.length]}
                  fillOpacity={0.25}
                />
              ))}
              <Legend />
              <Tooltip />
            </RadarChart>
          </ResponsiveContainer>
        </div>
      </article>

      <article className="chart-card chart-card--wide">
        <h4>Estabilidad política vs volatilidad FX</h4>
        <div className="chart-card__body">
          <ResponsiveContainer width="100%" height={260}>
            <BarChart data={metricsData} layout="vertical" margin={{ left: 12 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#d7e0e2" />
              <XAxis type="number" />
              <YAxis type="category" dataKey="name" width={40} />
              <Tooltip />
              <Legend />
              <Bar dataKey="estabilidad" name="Estabilidad política" fill="#007B88" radius={[0, 6, 6, 0]} />
              <Bar dataKey="fx" name="Volatilidad FX %" fill="#C45C26" radius={[0, 6, 6, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </article>
    </div>
  )
}

interface FactorBreakdownChartProps {
  risk: SupplierRisk
}

export function FactorBreakdownChart({ risk }: FactorBreakdownChartProps) {
  const data = Object.entries(risk.breakdown?.factors ?? {}).map(([key, factor]) => ({
    name: key.replaceAll('_', ' '),
    value: factor.points,
  }))

  if (data.length === 0) return null

  return (
    <article className="chart-card">
      <h4>Desglose de puntos</h4>
      <div className="chart-card__body chart-card__body--split">
        <ResponsiveContainer width="100%" height={240}>
          <PieChart>
            <Pie data={data} dataKey="value" nameKey="name" innerRadius={55} outerRadius={90} paddingAngle={3}>
              {data.map((entry, index) => (
                <Cell key={entry.name} fill={COLORS[index % COLORS.length]} />
              ))}
            </Pie>
            <Tooltip />
            <Legend />
          </PieChart>
        </ResponsiveContainer>
        <ResponsiveContainer width="100%" height={240}>
          <BarChart data={data}>
            <CartesianGrid strokeDasharray="3 3" stroke="#d7e0e2" />
            <XAxis dataKey="name" hide />
            <YAxis allowDecimals={false} />
            <Tooltip />
            <Bar dataKey="value" name="Puntos" fill="#007B88" radius={[8, 8, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </article>
  )
}
