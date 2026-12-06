import { useEffect, useRef, useState } from 'react'

export type ColorOption = {
  value: string
  label: string
  color: string
}

type Props = {
  value: string
  onChange: (value: string) => void
  options: ColorOption[]
  id?: string
}

/**
 * Select whose options carry a colored dot before the label.
 * The menu is height-capped and scrolls.
 */
export default function ColorSelect({ value, onChange, options, id }: Props) {
  const [open, setOpen] = useState(false)
  const rootRef = useRef<HTMLDivElement>(null)
  const current = options.find((option) => option.value === value) ?? options[0]

  useEffect(() => {
    function handleClickOutside(event: MouseEvent) {
      if (rootRef.current && !rootRef.current.contains(event.target as Node)) {
        setOpen(false)
      }
    }
    document.addEventListener('mousedown', handleClickOutside)
    return () => document.removeEventListener('mousedown', handleClickOutside)
  }, [])

  return (
    <div className="color-select" ref={rootRef}>
      <button
        type="button"
        id={id}
        className="color-select-button"
        aria-haspopup="listbox"
        aria-expanded={open}
        onClick={() => setOpen((prev) => !prev)}
      >
        <span className="dot" style={{ background: current?.color }} />
        <span className="color-select-label">{current?.label ?? value}</span>
        <span className="color-select-caret" aria-hidden="true">
          ▾
        </span>
      </button>

      {open ? (
        <ul className="combo-menu" role="listbox">
          {options.map((option) => (
            <li
              key={option.value}
              role="option"
              aria-selected={option.value === value}
              className={`combo-item${option.value === value ? ' is-active' : ''}`}
              onMouseDown={(event) => {
                event.preventDefault()
                onChange(option.value)
                setOpen(false)
              }}
            >
              <span className="dot" style={{ background: option.color }} />
              {option.label}
            </li>
          ))}
        </ul>
      ) : null}
    </div>
  )
}
