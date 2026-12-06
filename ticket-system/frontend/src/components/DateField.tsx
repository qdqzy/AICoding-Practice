import { useRef } from 'react'

/** ISO (YYYY-MM-DD) -> Indonesian display (DD/MM/YYYY). */
export function isoToId(iso: string): string {
  if (!iso) return ''
  const [year, month, day] = iso.split('-')
  if (!year || !month || !day) return ''
  return `${day}/${month}/${year}`
}

/**
 * Indonesian display (DD/MM/YYYY) -> ISO (YYYY-MM-DD).
 * Returns '' for empty input and null when the text is not a valid date.
 */
export function idToIso(text: string): string | null {
  const trimmed = text.trim()
  if (!trimmed) return ''
  const match = trimmed.match(/^(\d{1,2})[/\-.](\d{1,2})[/\-.](\d{4})$/)
  if (!match) return null
  const day = Number(match[1])
  const month = Number(match[2])
  const year = Number(match[3])
  const date = new Date(year, month - 1, day)
  if (
    date.getFullYear() !== year ||
    date.getMonth() !== month - 1 ||
    date.getDate() !== day
  ) {
    return null
  }
  const pad = (n: number) => String(n).padStart(2, '0')
  return `${year}-${pad(month)}-${pad(day)}`
}

type Props = {
  value: string
  onChange: (text: string) => void
  invalid?: boolean
  /** Fired when the field loses focus or Enter is pressed. */
  onCommit?: () => void
  /** Smaller variant for inline table editing. */
  compact?: boolean
  /** Focus the text input when it mounts. */
  autoFocus?: boolean
}

/**
 * A date input that always displays DD/MM/YYYY, regardless of the browser
 * locale, while still offering the native calendar picker.
 */
export default function DateField({ value, onChange, invalid, onCommit, compact, autoFocus }: Props) {
  const hiddenRef = useRef<HTMLInputElement>(null)
  const iso = idToIso(value) ?? ''

  function openPicker() {
    const element = hiddenRef.current
    if (!element) return
    const withPicker = element as HTMLInputElement & { showPicker?: () => void }
    if (typeof withPicker.showPicker === 'function') {
      withPicker.showPicker()
    } else {
      element.click()
    }
  }

  return (
    <div
      className={`datefield${invalid ? ' datefield--invalid' : ''}${compact ? ' datefield--compact' : ''}`}
    >
      <input
        className="datefield-text"
        type="text"
        inputMode="numeric"
        placeholder="dd/mm/yyyy"
        value={value}
        autoFocus={autoFocus}
        onChange={(event) => onChange(event.target.value)}
        onBlur={() => onCommit?.()}
        onKeyDown={(event) => {
          if (event.key === 'Enter') {
            event.preventDefault()
            event.currentTarget.blur()
          }
        }}
      />
      <button
        type="button"
        className="datefield-btn"
        onClick={openPicker}
        aria-label="Pick a date"
        title="Pick a date"
      >
        📅
      </button>
      <input
        ref={hiddenRef}
        type="date"
        className="datefield-native"
        tabIndex={-1}
        aria-hidden="true"
        value={iso}
        onChange={(event) => {
          onChange(isoToId(event.target.value))
          onCommit?.()
        }}
      />
    </div>
  )
}
