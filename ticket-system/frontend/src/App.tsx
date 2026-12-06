import { useEffect, useState } from 'react'
import type { Ticket, TicketInput } from './types'
import { TRANSITIONS, actionLabel } from './types'
import type { Stats, HistoryEntry, Person } from './api'
import {
  listTickets,
  updateTicket,
  deleteTicket,
  changeStatus,
  getStats,
  getHistory,
  listAssignees,
  addAssignee,
  removeAssignee,
  listReporters,
  addReporter,
  removeReporter,
} from './api'
import TicketForm from './components/TicketForm'
import DateField, { idToIso, isoToId } from './components/DateField'
import ShaderBackground from './components/ShaderBackground'

const STATUSES = ['open', 'in-progress', 'resolved', 'closed']
const PRIORITIES = ['high', 'medium', 'low']

type Tab = 'dashboard' | 'tickets' | 'create' | 'people'

type SortKey = 'urgent' | 'newest' | 'due' | 'priority' | 'status'

function ticketToInput(ticket: Ticket): TicketInput {
  return {
    title: ticket.title,
    description: ticket.description,
    priority: ticket.priority,
    assignee: ticket.assignee,
    category: ticket.category,
    impact: ticket.impact,
    reporter: ticket.reporter,
    location: ticket.location,
    due_date: ticket.due_date,
  }
}

function getInitialTheme(): 'light' | 'dark' {
  const saved = localStorage.getItem('theme')
  if (saved === 'dark') return 'dark'
  return 'light'
}

export default function App() {
  const [theme, setTheme] = useState<'light' | 'dark'>(getInitialTheme)
  const [tab, setTab] = useState<Tab>('tickets')

  useEffect(() => {
    document.documentElement.setAttribute('data-theme', theme)
    localStorage.setItem('theme', theme)
  }, [theme])

  return (
    <>
      {theme === 'dark' ? <ShaderBackground /> : null}
      <div className="app">
        <TopBar
          tab={tab}
          onTab={setTab}
          theme={theme}
          onToggle={() => setTheme((p) => (p === 'light' ? 'dark' : 'light'))}
        />

        {tab === 'dashboard' ? <Dashboard /> : null}
        {tab === 'tickets' ? <TicketListView /> : null}
        {tab === 'create' ? (
          <CreateView onDone={() => setTab('tickets')} />
        ) : null}
        {tab === 'people' ? <PeopleView /> : null}
      </div>
    </>
  )
}

/* ------------------------------------------------------------------ */
/* Top Bar                                                            */
/* ------------------------------------------------------------------ */
function TopBar({
  tab,
  onTab,
  theme,
  onToggle,
}: {
  tab: Tab
  onTab: (t: Tab) => void
  theme: 'light' | 'dark'
  onToggle: () => void
}) {
  const TABS: Array<{ id: Tab; label: string }> = [
    { id: 'dashboard', label: 'Dashboard' },
    { id: 'tickets', label: 'Tickets' },
    { id: 'create', label: 'Create' },
    { id: 'people', label: 'People' },
  ]

  return (
    <header className="topbar">
      <div className="topbar-row">
        <span className="topbar-brand">Ticket System</span>
        <button className="btn" onClick={onToggle}>
          {theme === 'light' ? '🌙 Dark' : '☀️ Light'}
        </button>
      </div>
      <nav className="topbar-tabs">
        {TABS.map((t) => (
          <button
            key={t.id}
            className={`tab ${tab === t.id ? 'tab-active' : ''}`}
            onClick={() => onTab(t.id)}
          >
            {t.label}
          </button>
        ))}
      </nav>
    </header>
  )
}

/* ------------------------------------------------------------------ */
/* Page header                                                        */
/* ------------------------------------------------------------------ */
function PageHeader({ title, subtitle }: { title: string; subtitle: string }) {
  return (
    <div className="page-head">
      <h2 className="page-title">{title}</h2>
      <p className="page-subtitle">{subtitle}</p>
    </div>
  )
}

/* ------------------------------------------------------------------ */
/* Dashboard                                                           */
/* ------------------------------------------------------------------ */
const STATUS_ICONS: Record<string, string> = {
  open: '📥',
  'in-progress': '🔧',
  resolved: '✅',
  closed: '📦',
}

const IMPACT_ICONS: Record<string, string> = {
  high: '🔥',
  medium: '⚡',
  low: '🌱',
  critical: '🚨',
}

function Dashboard() {
  const [stats, setStats] = useState<Stats | null>(null)
  const [recent, setRecent] = useState<Ticket[]>([])
  const [allTickets, setAllTickets] = useState<Ticket[]>([])
  const [error, setError] = useState('')

  useEffect(() => {
    getStats()
      .then(setStats)
      .catch((e) => setError(e instanceof Error ? e.message : 'Failed'))
    listTickets()
      .then((all) => {
        setAllTickets(all)
        setRecent(all.slice(0, 5))
      })
      .catch(() => {
        setAllTickets([])
        setRecent([])
      })
  }, [])

  if (error) return <div className="alert">{error}</div>
  if (!stats) return <p className="muted">Loading…</p>

  const total = Object.values(stats.by_status).reduce((a, b) => a + b, 0)
  const done = (stats.by_status.resolved ?? 0) + (stats.by_status.closed ?? 0)
  const rate = total === 0 ? 0 : Math.round((done / total) * 100)

  // Due-date attention: only count tickets that are still open work.
  const activeTickets = allTickets.filter((t) => t.status !== 'resolved' && t.status !== 'closed')
  const overdue = activeTickets.filter((t) => dueState(t.due_date) === 'overdue')
  const dueToday = activeTickets.filter((t) => dueState(t.due_date) === 'today')

  return (
    <div className="dashboard">
      <PageHeader
        title="Dashboard"
        subtitle={total === 0 ? 'No tickets yet — create one to get started.' : `${total} ticket${total === 1 ? '' : 's'} in the system`}
      />

      <div className="stat-grid">
        {STATUSES.map((s) => (
          <div key={s} className={`stat-card stat-card--${s}`}>
            <span className="stat-icon">{STATUS_ICONS[s]}</span>
            <span className="stat-number">{stats.by_status[s] ?? 0}</span>
            <span className="stat-label">{s}</span>
          </div>
        ))}
      </div>

      <div className="stat-grid stat-grid--priority">
        {PRIORITIES.map((p) => (
          <div key={p} className={`stat-card stat-card--priority stat-card--${p}`}>
            <span className="stat-icon">{IMPACT_ICONS[p] ?? '•'}</span>
            <span className="stat-number">{stats.by_priority[p] ?? 0}</span>
            <span className="stat-label">{p} priority</span>
          </div>
        ))}
      </div>

      <div className="attention-row">
        <section className={`panel-card attention ${overdue.length > 0 ? 'attention--alert' : ''}`}>
          <div className="panel-card-head">
            <h3>⚠️ Overdue</h3>
            <span className="stat-number small">{overdue.length}</span>
          </div>
          <p className="muted tiny">
            {overdue.length === 0
              ? 'Nothing past its due date.'
              : overdue.map((t) => t.code).join(', ')}
          </p>
        </section>

        <section className={`panel-card attention ${dueToday.length > 0 ? 'attention--warn' : ''}`}>
          <div className="panel-card-head">
            <h3>📅 Due today</h3>
            <span className="stat-number small">{dueToday.length}</span>
          </div>
          <p className="muted tiny">
            {dueToday.length === 0
              ? 'Nothing due today.'
              : dueToday.map((t) => t.code).join(', ')}
          </p>
        </section>
      </div>

      <section className="panel-card">
        <div className="panel-card-head">
          <h3>Resolution</h3>
          <span className="muted">{done} of {total} completed</span>
        </div>
        <div className="progress">
          <div className="progress-bar" style={{ width: `${rate}%` }} />
        </div>
        <p className="muted tiny">{rate}% resolved or closed</p>
      </section>

      <section className="panel-card">
        <div className="panel-card-head">
          <h3>Recent tickets</h3>
          <span className="muted">Latest 5</span>
        </div>
        {recent.length === 0 ? (
          <p className="muted">Nothing here yet.</p>
        ) : (
          <table className="table compact">
            <thead>
              <tr>
                <th>Code</th>
                <th>Title</th>
                <th>Status</th>
                <th>Priority</th>
              </tr>
            </thead>
            <tbody>
              {recent.map((t) => (
                <tr key={t.code}>
                  <td className="mono">{t.code}</td>
                  <td>{t.title}</td>
                  <td><span className={`badge badge-${t.status}`}>{t.status}</span></td>
                  <td><span className={`badge badge-${t.priority}`}>{t.priority}</span></td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </section>
    </div>
  )
}

/* ------------------------------------------------------------------ */
/* Create View                                                        */
/* ------------------------------------------------------------------ */
function CreateView({ onDone }: { onDone: () => void }) {
  return (
    <div className="narrow">
      <PageHeader title="New Ticket" subtitle="Record a fault or change request." />
      <TicketForm ticket={null} onClose={() => onDone()} onSaved={onDone} />
    </div>
  )
}

/* ------------------------------------------------------------------ */
/* People View                                                        */
/* ------------------------------------------------------------------ */
const PEOPLE_PAGE_SIZE = 5
const TICKET_PAGE_SIZE = 10

function PeopleView() {
  return (
    <div>
      <PageHeader
        title="People"
        subtitle="Names suggested for the assignee and reporter fields. You can still type any name on a ticket."
      />
      <PersonTable
        title="Assignees"
        hint="People who work tickets"
        load={listAssignees}
        add={addAssignee}
        remove={removeAssignee}
      />
      <PersonTable
        title="Reporters"
        hint="People who report tickets"
        load={listReporters}
        add={addReporter}
        remove={removeReporter}
      />
    </div>
  )
}

function PersonTable({
  title,
  hint,
  load,
  add,
  remove,
}: {
  title: string
  hint: string
  load: () => Promise<Person[]>
  add: (name: string, role: string) => Promise<unknown>
  remove: (name: string) => Promise<void>
}) {
  const [people, setPeople] = useState<Person[]>([])
  const [search, setSearch] = useState('')
  const [page, setPage] = useState(1)
  const [name, setName] = useState('')
  const [role, setRole] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)

  async function reload() {
    try {
      setPeople(await load())
      setError('')
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Failed to load')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    void reload()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  const keyword = search.trim().toLowerCase()
  const filtered = keyword
    ? people.filter(
        (p) =>
          p.name.toLowerCase().includes(keyword) ||
          (p.role ?? '').toLowerCase().includes(keyword),
      )
    : people

  const pageCount = Math.max(1, Math.ceil(filtered.length / PEOPLE_PAGE_SIZE))
  const currentPage = Math.min(page, pageCount)
  const pageItems = filtered.slice(
    (currentPage - 1) * PEOPLE_PAGE_SIZE,
    currentPage * PEOPLE_PAGE_SIZE,
  )

  async function handleAdd(event: React.FormEvent) {
    event.preventDefault()
    const trimmedName = name.trim()
    if (!trimmedName) return
    try {
      await add(trimmedName, role.trim())
      setName('')
      setRole('')
      setPage(1)
      await reload()
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Add failed')
    }
  }

  async function handleRemove(target: string) {
    try {
      await remove(target)
      setPage(1)
      await reload()
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Remove failed')
    }
  }

  return (
    <section className="panel-card">
      <div className="panel-card-head">
        <h3>{title}</h3>
        <span className="muted">
          {hint} · {people.length} total
        </span>
      </div>

      {error ? <div className="alert">{error}</div> : null}

      <form className="filterbar" onSubmit={(e) => void handleAdd(e)}>
        <input
          placeholder="Name"
          value={name}
          onChange={(e) => setName(e.target.value)}
          style={{ minWidth: 160, flex: 1 }}
        />
        <input
          placeholder="Role / position"
          value={role}
          onChange={(e) => setRole(e.target.value)}
          style={{ minWidth: 180, flex: 1 }}
        />
        <button type="submit" className="btn btn-primary" disabled={!name.trim()}>
          Add
        </button>
      </form>

      <div className="filterbar">
        <input
          placeholder={`Search ${title.toLowerCase()} by name or role…`}
          value={search}
          onChange={(e) => {
            setSearch(e.target.value)
            setPage(1)
          }}
        />
        {search ? (
          <button className="btn" onClick={() => { setSearch(''); setPage(1) }}>
            Clear
          </button>
        ) : null}
      </div>

      {loading ? <p className="muted">Loading…</p> : null}
      {!loading && filtered.length === 0 ? (
        <p className="muted">
          {people.length === 0 ? 'None yet.' : 'No matches for that search.'}
        </p>
      ) : null}

      {!loading && filtered.length > 0 ? (
        <>
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Name</th>
                  <th>Role / position</th>
                  <th></th>
                </tr>
              </thead>
              <tbody>
                {pageItems.map((person) => (
                  <tr key={person.name}>
                    <td>{person.name}</td>
                    <td>{person.role || <span className="muted">—</span>}</td>
                    <td className="actions">
                      <button className="btn btn-small btn-danger" onClick={() => void handleRemove(person.name)}>
                        Remove
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="pager">
            <span className="muted tiny">
              {filtered.length} result{filtered.length === 1 ? '' : 's'} · page {currentPage} of {pageCount}
            </span>
            <div className="pager-buttons">
              <button className="btn btn-small" disabled={currentPage <= 1} onClick={() => setPage(currentPage - 1)}>
                Prev
              </button>
              <button className="btn btn-small" disabled={currentPage >= pageCount} onClick={() => setPage(currentPage + 1)}>
                Next
              </button>
            </div>
          </div>
        </>
      ) : null}
    </section>
  )
}

/* ------------------------------------------------------------------ */
/* Ticket List                                                        */
/* ------------------------------------------------------------------ */
function TicketListView() {
  const [tickets, setTickets] = useState<Ticket[]>([])
  const [selectedCode, setSelectedCode] = useState<string | null>(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)

  const [filterStatus, setFilterStatus] = useState('')
  const [filterPriority, setFilterPriority] = useState('')
  const [filterAssignee, setFilterAssignee] = useState('')
  const [filterQ, setFilterQ] = useState('')
  const [page, setPage] = useState(1)
  const hasFilter =
    filterStatus !== '' || filterPriority !== '' || filterAssignee !== '' || filterQ !== ''

  function reload() {
    setLoading(true)
    listTickets({
      status: filterStatus || undefined,
      priority: filterPriority || undefined,
      assignee: filterAssignee || undefined,
      q: filterQ || undefined,
    })
      .then((data) => {
        setTickets(data)
        setError('')
      })
      .catch((e) => setError(e instanceof Error ? e.message : 'Failed'))
      .finally(() => setLoading(false))
  }

  useEffect(() => {
    setPage(1)
    void reload()
  }, [filterStatus, filterPriority, filterAssignee, filterQ])

  async function handleDelete(code: string) {
    if (!window.confirm(`Delete ${code}?`)) return
    try {
      await deleteTicket(code)
      setSelectedCode(null)
      void reload()
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Delete failed')
    }
  }

  async function handleStatus(code: string, target: string) {
    try {
      await changeStatus(code, target)
      void reload()
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Status change failed')
    }
  }

  /* ---- sorting ---- */
  const [sortKey, setSortKey] = useState<SortKey>('urgent')
  const [assigneeOptions, setAssigneeOptions] = useState<string[]>([])

  useEffect(() => {
    listAssignees()
      .then((people) => setAssigneeOptions(people.map((p) => p.name)))
      .catch(() => setAssigneeOptions([]))
  }, [])

  const PRIORITY_RANK: Record<string, number> = { high: 0, medium: 1, low: 2 }
  const STATUS_RANK: Record<string, number> = {
    open: 0,
    'in-progress': 1,
    resolved: 2,
    closed: 3,
  }

  function dueRank(ticket: Ticket): number {
    const state = dueState(ticket.due_date)
    if (state === 'overdue') return 0
    if (state === 'today') return 1
    if (state === 'soon') return 2
    if (state === 'later') return 3
    return 4
  }

  /** True when the ticket is unfinished and due within three days (or overdue). */
  function isUrgent(ticket: Ticket): boolean {
    const state = dueState(ticket.due_date)
    const finished = ticket.status === 'resolved' || ticket.status === 'closed'
    return !finished && (state === 'overdue' || state === 'today' || state === 'soon')
  }

  const sorted = [...tickets].sort((a, b) => {
    if (sortKey === 'urgent') {
      const ua = isUrgent(a) ? 0 : 1
      const ub = isUrgent(b) ? 0 : 1
      if (ua !== ub) return ua - ub
      return dueRank(a) - dueRank(b) || b.code.localeCompare(a.code)
    }
    if (sortKey === 'due') {
      return dueRank(a) - dueRank(b) || b.code.localeCompare(a.code)
    }
    if (sortKey === 'priority') {
      return PRIORITY_RANK[a.priority] - PRIORITY_RANK[b.priority] || b.code.localeCompare(a.code)
    }
    if (sortKey === 'status') {
      return STATUS_RANK[a.status] - STATUS_RANK[b.status] || b.code.localeCompare(a.code)
    }
    return b.code.localeCompare(a.code) // newest
  })

  const pageCount = Math.max(1, Math.ceil(sorted.length / TICKET_PAGE_SIZE))
  const currentPage = Math.min(page, pageCount)
  const pageItems = sorted.slice(
    (currentPage - 1) * TICKET_PAGE_SIZE,
    currentPage * TICKET_PAGE_SIZE,
  )

  /* ---- inline assignee edit ---- */
  const [assigneeDrafts, setAssigneeDrafts] = useState<Record<string, string>>({})

  /* ---- due date modal ---- */
  const [dueModalTicket, setDueModalTicket] = useState<Ticket | null>(null)

  async function saveAssignee(ticket: Ticket) {
    const draft = assigneeDrafts[ticket.code]
    if (draft === undefined) return
    const value = draft.trim()
    setAssigneeDrafts((prev) => {
      const next = { ...prev }
      delete next[ticket.code]
      return next
    })
    if (value === ticket.assignee) return
    if (!value) {
      setError('Assignee must not be empty')
      return
    }
    try {
      await updateTicket(ticket.code, {
        title: ticket.title,
        description: ticket.description,
        priority: ticket.priority,
        assignee: value,
        category: ticket.category,
        impact: ticket.impact,
        reporter: ticket.reporter,
        location: ticket.location,
        due_date: ticket.due_date,
      })
      void reload()
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Assignee change failed')
    }
  }

  const selected = selectedCode ? tickets.find((t) => t.code === selectedCode) ?? null : null

  if (selected) {
    return (
      <TicketDetail
        ticket={selected}
        onBack={() => setSelectedCode(null)}
        onChanged={() => { void reload() }}
      />
    )
  }

  return (
    <>
      <PageHeader
        title="Tickets"
        subtitle={
          loading
            ? 'Loading tickets…'
            : `${tickets.length} ticket${tickets.length === 1 ? '' : 's'}${hasFilter ? ' matching your filters' : ' in total'}`
        }
      />

      {error ? <div className="alert">{error}</div> : null}

      <div className="filterbar">
        <select value={filterStatus} onChange={(e) => setFilterStatus(e.target.value)}>
          <option value="">All statuses</option>
          {STATUSES.map((s) => (<option key={s} value={s}>{s}</option>))}
        </select>
        <select value={filterPriority} onChange={(e) => setFilterPriority(e.target.value)}>
          <option value="">All priorities</option>
          {PRIORITIES.map((p) => (<option key={p} value={p}>{p}</option>))}
        </select>
        <select value={filterAssignee} onChange={(e) => setFilterAssignee(e.target.value)}>
          <option value="">All assignees</option>
          {assigneeOptions.map((name) => (<option key={name} value={name}>{name}</option>))}
        </select>
        <select value={sortKey} onChange={(e) => setSortKey(e.target.value as SortKey)}>
          <option value="urgent">Sort: urgent first</option>
          <option value="due">Sort: due date</option>
          <option value="priority">Sort: priority</option>
          <option value="status">Sort: status</option>
          <option value="newest">Sort: newest</option>
        </select>
        <input
          placeholder="Search title or description…"
          value={filterQ}
          onChange={(e) => setFilterQ(e.target.value)}
        />
        {hasFilter ? <button className="btn" onClick={() => { setFilterStatus(''); setFilterPriority(''); setFilterAssignee(''); setFilterQ('') }}>Clear</button> : null}
      </div>

      <datalist id="assignee-options">
        {assigneeOptions.map((name) => (
          <option key={name} value={name} />
        ))}
      </datalist>

      {!loading && tickets.length === 0 ? (
        <div className="empty">
          {hasFilter ? (
            <><p>No matching tickets.</p><p className="muted">Try different filters.</p></>
          ) : (
            <><p>No tickets yet.</p><p className="muted">Go to the Create tab to add one.</p></>
          )}
        </div>
      ) : null}

      {!loading && tickets.length > 0 ? (
        <div className="table-wrap">
          <table className="tickets-table">
            <thead>
              <tr>
                <th className="col-code">Code</th>
                <th>Title</th>
                <th className="col-cat">Category</th>
                <th className="col-status">Status</th>
                <th className="col-priority">Priority</th>
                <th className="col-assignee">Assignee</th>
                <th className="col-due">Due</th>
                <th className="col-actions">Actions</th>
              </tr>
            </thead>
            <tbody>
              {pageItems.map((ticket) => {
                const targets = TRANSITIONS[ticket.status] ?? []
                const due = dueState(ticket.due_date)
                const urgent = isUrgent(ticket)
                const finished = ticket.status === 'resolved' || ticket.status === 'closed'
                return (
                  <tr key={ticket.code} className={urgent ? 'row-urgent' : undefined}>
                    <td className="mono">{ticket.code}</td>
                    <td><button className="link" onClick={() => setSelectedCode(ticket.code)}>{ticket.title}</button></td>
                    <td><span className="badge badge-muted">{ticket.category}</span></td>
                    <td><span className={`badge badge-${ticket.status}`}>{ticket.status}</span></td>
                    <td><span className={`badge badge-${ticket.priority}`}>{ticket.priority}</span></td>
                    <td>
                      <input
                        className="inline-input"
                        list="assignee-options"
                        value={assigneeDrafts[ticket.code] ?? ticket.assignee}
                        onChange={(e) =>
                          setAssigneeDrafts((prev) => ({ ...prev, [ticket.code]: e.target.value }))
                        }
                        onBlur={() => void saveAssignee(ticket)}
                        onKeyDown={(e) => {
                          if (e.key === 'Enter') {
                            e.currentTarget.blur()
                          }
                        }}
                      />
                    </td>
                    <td className="col-due">
                      <button
                        type="button"
                        className={`due-display ${ticket.due_date && !finished ? `due-display--${due}` : ''}`}
                        title="Click to change the closure deadline"
                        onClick={() => setDueModalTicket(ticket)}
                      >
                        {ticket.due_date ? formatDateOnly(ticket.due_date) : 'Set date'}
                        {ticket.due_date && !finished && due !== 'later' ? (
                          <em className={`due-flag due-flag--${due}`}>
                            {DUE_LABEL[due as DueState]}
                          </em>
                        ) : null}
                      </button>
                    </td>
                    <td className="actions">
                      <div className="actions-grid">
                        {targets.map((target, index) => {
                          const column = targets.length === 1 ? 2 : index + 1
                          return (
                            <button
                              key={target}
                              style={{ gridColumn: column }}
                              className="btn btn-small btn-primary"
                              onClick={() => void handleStatus(ticket.code, target)}
                            >
                              {actionLabel(ticket.status, target)}
                            </button>
                          )
                        })}
                        <button
                          style={{ gridColumn: 3 }}
                          className="btn btn-small btn-danger"
                          onClick={() => void handleDelete(ticket.code)}
                        >
                          Delete
                        </button>
                      </div>
                    </td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>
      ) : null}

      {!loading && tickets.length > 0 ? (
        <div className="pager">
          <span className="muted tiny">
            {sorted.length} ticket{sorted.length === 1 ? '' : 's'} · page {currentPage} of {pageCount}
          </span>
          <div className="pager-buttons">
            <button className="btn btn-small" disabled={currentPage <= 1} onClick={() => setPage(currentPage - 1)}>
              Prev
            </button>
            <button className="btn btn-small" disabled={currentPage >= pageCount} onClick={() => setPage(currentPage + 1)}>
              Next
            </button>
          </div>
        </div>
      ) : null}

      {dueModalTicket ? (
        <DueModal
          ticket={dueModalTicket}
          onClose={() => setDueModalTicket(null)}
          onSaved={() => {
            setDueModalTicket(null)
            void reload()
          }}
        />
      ) : null}
    </>
  )
}

/* ------------------------------------------------------------------ */
/* Due date modal                                                     */
/* ------------------------------------------------------------------ */
function DueModal({
  ticket,
  onClose,
  onSaved,
}: {
  ticket: Ticket
  onClose: () => void
  onSaved: () => void
}) {
  const [text, setText] = useState(isoToId(ticket.due_date ?? ''))
  const [error, setError] = useState('')
  const [saving, setSaving] = useState(false)

  async function handleSave() {
    const iso = idToIso(text)
    if (iso === null) {
      setError('Closure deadline must be a valid date in DD/MM/YYYY format')
      return
    }
    setSaving(true)
    try {
      await updateTicket(ticket.code, { ...ticketToInput(ticket), due_date: iso || null })
      onSaved()
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Save failed')
    } finally {
      setSaving(false)
    }
  }

  return (
    <div className="modal-backdrop" onMouseDown={onClose}>
      <div
        className="modal"
        role="dialog"
        aria-modal="true"
        aria-label="Change closure deadline"
        onMouseDown={(event) => event.stopPropagation()}
      >
        <div className="modal-head">
          <h3>Closure deadline</h3>
          <button type="button" className="btn" onClick={onClose}>
            ✕
          </button>
        </div>
        <p className="muted modal-ticket">
          {ticket.code} — {ticket.title}
        </p>

        <DateField
          autoFocus
          value={text}
          onChange={setText}
          invalid={text.trim() !== '' && idToIso(text) === null}
        />

        {error ? <div className="alert">{error}</div> : null}

        <div className="modal-actions">
          <button type="button" className="btn" onClick={onClose}>
            Cancel
          </button>
          <button type="button" className="btn btn-primary" disabled={saving} onClick={() => void handleSave()}>
            {saving ? 'Saving…' : 'Save'}
          </button>
        </div>
      </div>
    </div>
  )
}

/* ------------------------------------------------------------------ */
/* Ticket Detail                                                      */
/* ------------------------------------------------------------------ */
function TicketDetail({
  ticket,
  onBack,
  onChanged,
}: {
  ticket: Ticket
  onBack: () => void
  onChanged: () => void
}) {
  const [editing, setEditing] = useState(false)
  const [history, setHistory] = useState<HistoryEntry[]>([])
  const [historyLoading, setHistoryLoading] = useState(true)
  const [error, setError] = useState('')
  const targets = TRANSITIONS[ticket.status] ?? []

  useEffect(() => {
    getHistory(ticket.code)
      .then(setHistory)
      .catch((e) => setError(e instanceof Error ? e.message : 'Failed'))
      .finally(() => setHistoryLoading(false))
  }, [ticket.code])

  async function handleStatusChange(target: string) {
    try {
      await changeStatus(ticket.code, target)
      onChanged()
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Status change failed')
    }
  }

  if (editing) {
    return (
      <TicketForm
        ticket={ticket}
        onClose={() => setEditing(false)}
        onSaved={() => { setEditing(false); onChanged() }}
      />
    )
  }

  return (
    <div className="detail">
      {error ? <div className="alert">{error}</div> : null}

      <div className="detail-head">
        <button className="btn" onClick={onBack}>← Back</button>
        <div className="actions">
          <button className="btn" onClick={() => setEditing(true)}>Edit</button>
          {targets.length > 0 ? (
            targets.map((target) => (
              <button key={target} className="btn btn-primary" onClick={() => void handleStatusChange(target)}>
                {actionLabel(ticket.status, target)}
              </button>
            ))
          ) : null}
        </div>
      </div>

      <h2 className="detail-title">
        <span className="mono">{ticket.code}</span> — {ticket.title}
      </h2>

      <div className="detail-meta">
        <span className={`badge badge-${ticket.status}`}>{ticket.status}</span>
        <span className={`badge badge-${ticket.priority}`}>{ticket.priority}</span>
        <span className="badge badge-impact">{ticket.impact} impact</span>
        <span className="badge badge-category">{ticket.category}</span>
        <span className="muted">Assignee: {ticket.assignee}</span>
      </div>

      <section className="detail-section">
        <h3>Description</h3>
        <p className="detail-desc">{ticket.description}</p>
      </section>

      <section className="detail-section">
        <h3>Details</h3>
        <dl className="detail-grid">
          <div>
            <dt>Reporter</dt>
            <dd>{ticket.reporter || '—'}</dd>
          </div>
          <div>
            <dt>Location</dt>
            <dd>{ticket.location || '—'}</dd>
          </div>
          <div>
            <dt>Closure deadline</dt>
            <dd>{ticket.due_date ? formatDateOnly(ticket.due_date) : '—'}</dd>
          </div>
          <div>
            <dt>Created</dt>
            <dd>{formatDate(ticket.created_at)}</dd>
          </div>
          <div>
            <dt>Updated</dt>
            <dd>{formatDate(ticket.updated_at)}</dd>
          </div>
        </dl>
      </section>

      <section className="detail-section">
        <h3>History</h3>
        {historyLoading ? <p className="muted">Loading…</p> : null}
        {!historyLoading && history.length === 0 ? (
          <p className="muted">No status changes recorded yet.</p>
        ) : null}
        {!historyLoading && history.length > 0 ? (
          <div className="timeline">
            {history.map((entry) => (
              <div key={entry.id} className="timeline-item">
                <div className="timeline-dot" />
                <div className="timeline-body">
                  <span className={`badge badge-${entry.old_status}`}>{entry.old_status}</span>
                  <span className="timeline-arrow">→</span>
                  <span className={`badge badge-${entry.new_status}`}>{entry.new_status}</span>
                  <span className="muted" style={{ marginLeft: 8 }}>
                    by {entry.assignee} — {formatDate(entry.changed_at)}
                  </span>
                </div>
              </div>
            ))}
          </div>
        ) : null}
      </section>
    </div>
  )
}

/** Indonesian-style date: DD/MM/YYYY. */
function formatDateOnly(isoDate: string): string {
  const parts = isoDate.split('-')
  if (parts.length !== 3) return isoDate
  const [year, month, day] = parts
  return `${day}/${month}/${year}`
}

/** Indonesian-style date and time: DD/MM/YYYY HH:mm. */
function formatDate(iso: string): string {
  const date = new Date(iso)
  if (Number.isNaN(date.getTime())) return iso
  const pad = (n: number) => String(n).padStart(2, '0')
  return `${pad(date.getDate())}/${pad(date.getMonth() + 1)}/${date.getFullYear()} ${pad(date.getHours())}:${pad(date.getMinutes())}`
}

/** Local calendar day as YYYY-MM-DD. */
function todayISO(): string {
  const now = new Date()
  const pad = (n: number) => String(n).padStart(2, '0')
  return `${now.getFullYear()}-${pad(now.getMonth() + 1)}-${pad(now.getDate())}`
}

export type DueState = 'overdue' | 'today' | 'soon' | 'later'

/** Classify a due date relative to today. Returns null when there is none. */
export function dueState(dueDate: string | null): DueState | null {
  if (!dueDate) return null
  const today = todayISO()
  if (dueDate < today) return 'overdue'
  if (dueDate === today) return 'today'
  const threeDays = new Date()
  threeDays.setDate(threeDays.getDate() + 3)
  const pad = (n: number) => String(n).padStart(2, '0')
  const limit = `${threeDays.getFullYear()}-${pad(threeDays.getMonth() + 1)}-${pad(threeDays.getDate())}`
  return dueDate <= limit ? 'soon' : 'later'
}

const DUE_LABEL: Record<DueState, string> = {
  overdue: 'overdue',
  today: 'due today',
  soon: 'due soon',
  later: '',
}