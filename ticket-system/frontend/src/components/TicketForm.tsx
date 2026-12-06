import { useEffect, useState } from 'react'
import type { Ticket, TicketInput } from '../types'
import { CATEGORIES } from '../types'
import { createTicket, updateTicket, listAssignees, listReporters, ApiError } from '../api'
import DateField, { idToIso, isoToId } from './DateField'
import ComboBox from './ComboBox'
import ColorSelect, { type ColorOption } from './ColorSelect'
import Toast from './Toast'

const IMPACT_OPTIONS: ColorOption[] = [
  { value: 'low', label: 'low', color: '#17a34a' },
  { value: 'medium', label: 'medium', color: '#f0a020' },
  { value: 'high', label: 'high', color: '#d92d20' },
  { value: 'critical', label: 'critical', color: '#7f1d1d' },
]

const PRIORITY_OPTIONS: ColorOption[] = [
  { value: 'high', label: 'high', color: '#d92d20' },
  { value: 'medium', label: 'medium', color: '#f0a020' },
  { value: 'low', label: 'low', color: '#8a94a6' },
]

type Props = {
  ticket: Ticket | null
  onClose: () => void
  onSaved: () => void
}

export default function TicketForm({ ticket, onClose, onSaved }: Props) {
  const [title, setTitle] = useState(ticket?.title ?? '')
  const [description, setDescription] = useState(ticket?.description ?? '')
  const [priority, setPriority] = useState(ticket?.priority ?? 'medium')
  const [assignee, setAssignee] = useState(ticket?.assignee ?? '')
  const [category, setCategory] = useState(ticket?.category ?? 'other')
  const [impact, setImpact] = useState(ticket?.impact ?? 'medium')
  const [reporter, setReporter] = useState(ticket?.reporter ?? '')
  const [location, setLocation] = useState(ticket?.location ?? '')
  const [dueText, setDueText] = useState(isoToId(ticket?.due_date ?? ''))
  const [assignees, setAssignees] = useState<string[]>([])
  const [reporters, setReporters] = useState<string[]>([])
  const [fieldErrors, setFieldErrors] = useState<Record<string, string>>({})
  const [toast, setToast] = useState<string | null>(null)
  const [submitting, setSubmitting] = useState(false)

  useEffect(() => {
    listAssignees()
      .then((people) => setAssignees(people.map((p) => p.name)))
      .catch(() => setAssignees([]))
    listReporters()
      .then((people) => setReporters(people.map((p) => p.name)))
      .catch(() => setReporters([]))
  }, [])

  const err = (field: string) => Boolean(fieldErrors[field])

  async function handleSubmit(event: React.FormEvent) {
    event.preventDefault()

    const dueIso = idToIso(dueText)
    if (dueText.trim() === '') {
      setFieldErrors({ due_date: 'Closure deadline is required' })
      setToast('Closure deadline is required')
      return
    }
    if (dueIso === null) {
      setFieldErrors({ due_date: 'Closure deadline must be a valid date in DD/MM/YYYY format' })
      setToast('Closure deadline must be a valid date in DD/MM/YYYY format')
      return
    }

    setSubmitting(true)
    setFieldErrors({})
    const input: TicketInput = {
      title,
      description,
      priority,
      assignee,
      category,
      impact,
      reporter,
      location,
      due_date: dueIso || null,
    }
    try {
      if (ticket) {
        await updateTicket(ticket.code, input)
      } else {
        await createTicket(input)
      }
      onSaved()
    } catch (caught) {
      if (caught instanceof ApiError && caught.fields) {
        setFieldErrors(caught.fields)
        setToast(caught.message)
      } else {
        setFieldErrors({})
        setToast(caught instanceof Error ? caught.message : 'Save failed')
      }
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <>
      <form className="form" onSubmit={(event) => void handleSubmit(event)}>
        <div className="form-head">
          <div>
            <h2>{ticket ? `Edit ${ticket.code}` : 'New Ticket'}</h2>
            <p className="muted">
              {ticket ? 'Update the ticket details below.' : 'Record a fault or change request.'}
            </p>
          </div>
          <button type="button" className="btn" onClick={onClose}>
            Cancel
          </button>
        </div>

        <div className="form-section">
          <h3 className="form-section-title">Summary</h3>

          <div className={err('title') ? 'field field--error' : 'field'}>
            <span>Title</span>
            <input
              value={title}
              onChange={(event) => setTitle(event.target.value)}
              placeholder="Short, specific description of the issue"
            />
          </div>

          <div className={err('description') ? 'field field--error' : 'field'}>
            <span>Description</span>
            <textarea
              rows={5}
              value={description}
              onChange={(event) => setDescription(event.target.value)}
              placeholder="Symptoms, impact, what has been tried, and any relevant context"
            />
          </div>
        </div>

        <div className="form-section">
          <h3 className="form-section-title">Classification</h3>

          <div className="form-grid">
            <div className={err('category') ? 'field field--error' : 'field'}>
              <span>Category</span>
              <select value={category} onChange={(event) => setCategory(event.target.value)}>
                {CATEGORIES.map((value) => (
                  <option key={value} value={value}>
                    {value}
                  </option>
                ))}
              </select>
            </div>

            <div className={err('impact') ? 'field field--error' : 'field'}>
              <span>Impact</span>
              <ColorSelect value={impact} onChange={setImpact} options={IMPACT_OPTIONS} />
            </div>

            <div className={err('priority') ? 'field field--error' : 'field'}>
              <span>Priority</span>
              <ColorSelect value={priority} onChange={setPriority} options={PRIORITY_OPTIONS} />
            </div>

            <div className={err('due_date') ? 'field field--error' : 'field'}>
              <span>Closure deadline</span>
              <DateField
                value={dueText}
                onChange={setDueText}
                invalid={dueText.trim() !== '' && idToIso(dueText) === null}
              />
            </div>
          </div>
        </div>

        <div className="form-section">
          <h3 className="form-section-title">People and place</h3>

          <div className="form-grid">
            <div className={err('assignee') ? 'field field--error' : 'field'}>
              <span>Assignee</span>
              <ComboBox
                value={assignee}
                onChange={setAssignee}
                options={assignees}
                placeholder="Type any name"
              />
            </div>

            <div className={err('reporter') ? 'field field--error' : 'field'}>
              <span>Reporter</span>
              <ComboBox
                value={reporter}
                onChange={setReporter}
                options={reporters}
                placeholder="Who reported it"
              />
            </div>

            <div className={err('location') ? 'field field--error field--full' : 'field field--full'}>
              <span>Location</span>
              <input
                value={location}
                onChange={(event) => setLocation(event.target.value)}
                placeholder="Site, room, or rack"
              />
            </div>
          </div>
        </div>

        <div className="form-actions">
          <button type="submit" className="btn btn-primary" disabled={submitting}>
            {submitting ? 'Saving...' : ticket ? 'Save changes' : 'Create ticket'}
          </button>
          <button type="button" className="btn" onClick={onClose}>
            Cancel
          </button>
        </div>
      </form>

      {toast ? <Toast message={toast} onDismiss={() => setToast(null)} /> : null}
    </>
  )
}
