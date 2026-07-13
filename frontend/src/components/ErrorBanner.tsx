interface ErrorBannerProps {
  message: string
  onDismiss?: () => void
}

export function ErrorBanner({ message, onDismiss }: ErrorBannerProps) {
  return (
    <div className="banner banner--error" role="alert">
      <div>
        <strong>Error</strong>
        <p>{message}</p>
      </div>
      {onDismiss ? (
        <button type="button" className="btn btn--ghost" onClick={onDismiss}>
          Cerrar
        </button>
      ) : null}
    </div>
  )
}
