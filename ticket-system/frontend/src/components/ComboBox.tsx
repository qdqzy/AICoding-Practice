import { useEffect, useRef, useState } from 'react'

type Props = {
  value: string
  onChange: (value: string) => void
  options: string[]
  placeholder?: string
  id?: string
}

/**
 * Text input that suggests matching options while still allowing free text.
 * The menu is height-capped and scrolls.
 */
export default function ComboBox({ value, onChange, options, placeholder, id }: Props) {
  const [open, setOpen] = useState(false)
  const [active, setActive] = useState(-1)
  const rootRef = useRef<HTMLDivElement>(null)

  const keyword = value.trim().toLowerCase()
  const filtered = keyword
    ? options.filter((option) => option.toLowerCase().includes(keyword))
    : options

  useEffect(() => {
    function handleClickOutside(event: MouseEvent) {
      if (rootRef.current && !rootRef.current.contains(event.target as Node)) {
        setOpen(false)
      }
    }
    document.addEventListener('mousedown', handleClickOutside)
    return () => document.removeEventListener('mousedown', handleClickOutside)
  }, [])

  function pick(option: string) {
    onChange(option)
    setOpen(false)
    setActive(-1)
  }

  return (
    <div className="combo" ref={rootRef}>
      <input
        id={id}
        className="combo-input"
        value={value}
        placeholder={placeholder}
        autoComplete="off"
        onChange={(event) => {
          onChange(event.target.value)
          setOpen(true)
          setActive(-1)
        }}
        onFocus={() => setOpen(true)}
        onKeyDown={(event) => {
          if (event.key === 'ArrowDown') {
            event.preventDefault()
            setOpen(true)
            setActive((prev) => Math.min(prev + 1, filtered.length - 1))
          } else if (event.key === 'ArrowUp') {
            event.preventDefault()
            setActive((prev) => Math.max(prev - 1, 0))
          } else if (event.key === 'Enter') {
            if (open && active >= 0 && filtered[active]) {
              event.preventDefault()
              pick(filtered[active])
            }
          } else if (event.key === 'Escape') {
            setOpen(false)
          }
        }}
      />

      {open && filtered.length > 0 ? (
        <ul className="combo-menu" role="listbox">
          {filtered.map((option, index) => (
            <li
              key={option}
              role="option"
              aria-selected={index === active}
              className={`combo-item${index === active ? ' is-active' : ''}`}
              onMouseDown={(event) => {
                event.preventDefault()
                pick(option)
              }}
              onMouseEnter={() => setActive(index)}
            >
              {option}
            </li>
          ))}
        </ul>
      ) : null}

      {open && filtered.length === 0 && keyword ? (
        <ul className="combo-menu" role="listbox">
          <li className="combo-empty">No match — press Enter to keep “{value.trim()}”</li>
        </ul>
      ) : null}
    </div>
  )
}
