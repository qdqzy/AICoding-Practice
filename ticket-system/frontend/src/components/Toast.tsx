import { useEffect } from 'react'

type Props = {
  message: string
  onDismiss: () => void
  duration?: number
}

/** A floating notification that auto-dismisses after a few seconds. */
export default function Toast({ message, onDismiss, duration = 5000 }: Props) {
  useEffect(() => {
    const timer = setTimeout(onDismiss, duration)
    return () => clearTimeout(timer)
  }, [message, duration, onDismiss])

  return (
    <div className="toast" role="alert">
      <span className="toast-icon">⚠️</span>
      <span className="toast-message">{message}</span>
      <button type="button" className="toast-close" onClick={onDismiss} aria-label="Dismiss">
        ✕
      </button>
    </div>
  )
}
