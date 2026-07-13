import { useEffect } from 'react'

interface ToastProps {
  title: string
  message?: string
  visible: boolean
  onClose: () => void
  durationMs?: number
}

export function Toast({
  title,
  message,
  visible,
  onClose,
  durationMs = 3000,
}: ToastProps) {
  useEffect(() => {
    if (!visible) return
    const timer = window.setTimeout(onClose, durationMs)
    return () => window.clearTimeout(timer)
  }, [visible, durationMs, onClose])

  if (!visible) return null

  return (
    <div className="toast toast-enter" role="status" aria-live="polite">
      <i className="ph-fill ph-check-circle toast__icon" aria-hidden />
      <div>
        <p className="toast__title">{title}</p>
        {message ? <p className="toast__message">{message}</p> : null}
      </div>
    </div>
  )
}
