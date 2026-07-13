export function formatDate(value: string | null | undefined): string {
  if (!value) return '—'
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return value
  return new Intl.DateTimeFormat('es-EC', {
    dateStyle: 'medium',
    timeStyle: 'short',
  }).format(date)
}

export function levelLabel(level: string): string {
  switch (level) {
    case 'low':
      return 'Bajo'
    case 'medium':
      return 'Medio'
    case 'high':
      return 'Alto'
    default:
      return level
  }
}
