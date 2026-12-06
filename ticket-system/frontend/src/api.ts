import type { Ticket, TicketInput } from './types'

const API = '/api'

/** An error carrying optional field-level messages ({field: message}). */
export class ApiError extends Error {
  fields: Record<string, string> | null
  constructor(message: string, fields: Record<string, string> | null) {
    super(message)
    this.fields = fields
  }
}

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(API + path, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  })
  if (res.status === 204) {
    return undefined as T
  }
  const body = await res.json().catch(() => null)
  if (!res.ok) {
    throw toApiError(body)
  }
  return body as T
}

function toApiError(body: unknown): ApiError {
  const detail = body && typeof body === 'object' ? (body as { detail?: unknown }).detail : undefined
  if (detail && typeof detail === 'object' && !Array.isArray(detail)) {
    const fields = detail as Record<string, string>
    return new ApiError(Object.values(fields).join(' '), fields)
  }
  const message = typeof detail === 'string' ? detail : 'Request failed'
  return new ApiError(message, null)
}

/* ---------------------------------------------------------------- tickets */

export interface ListParams {
  status?: string
  priority?: string
  assignee?: string
  q?: string
}

export function listTickets(params?: ListParams): Promise<Ticket[]> {
  const search = new URLSearchParams()
  if (params?.status) search.set('status', params.status)
  if (params?.priority) search.set('priority', params.priority)
  if (params?.assignee) search.set('assignee', params.assignee)
  if (params?.q) search.set('q', params.q)
  const qs = search.toString()
  return request<Ticket[]>(`/tickets${qs ? `?${qs}` : ''}`)
}

export function createTicket(input: TicketInput): Promise<Ticket> {
  return request<Ticket>('/tickets', { method: 'POST', body: JSON.stringify(input) })
}

export function updateTicket(code: string, input: TicketInput): Promise<Ticket> {
  return request<Ticket>(`/tickets/${code}`, { method: 'PUT', body: JSON.stringify(input) })
}

export function deleteTicket(code: string): Promise<void> {
  return request<void>(`/tickets/${code}`, { method: 'DELETE' })
}

export function changeStatus(code: string, status: string): Promise<Ticket> {
  return request<Ticket>(`/tickets/${code}/status`, {
    method: 'POST',
    body: JSON.stringify({ status }),
  })
}

export interface HistoryEntry {
  id: number
  old_status: string
  new_status: string
  assignee: string
  changed_at: string
}

export function getHistory(code: string): Promise<HistoryEntry[]> {
  return request<HistoryEntry[]>(`/tickets/${code}/history`)
}

/* ------------------------------------------------------------------ stats */

export interface Stats {
  by_status: Record<string, number>
  by_priority: Record<string, number>
}

export function getStats(): Promise<Stats> {
  return request<Stats>('/stats')
}

/* -------------------------------------------------------------- assignees */

export interface Person {
  name: string
  role: string
}

export function listAssignees(): Promise<Person[]> {
  return request<Person[]>('/assignees')
}

export function addAssignee(name: string, role: string): Promise<Person> {
  return request<Person>(
    `/assignees?name=${encodeURIComponent(name)}&role=${encodeURIComponent(role)}`,
    { method: 'POST' },
  )
}

export function removeAssignee(name: string): Promise<void> {
  return request<void>(`/assignees/${encodeURIComponent(name)}`, { method: 'DELETE' })
}

/* -------------------------------------------------------------- reporters */

export function listReporters(): Promise<Person[]> {
  return request<Person[]>('/reporters')
}

export function addReporter(name: string, role: string): Promise<Person> {
  return request<Person>(
    `/reporters?name=${encodeURIComponent(name)}&role=${encodeURIComponent(role)}`,
    { method: 'POST' },
  )
}

export function removeReporter(name: string): Promise<void> {
  return request<void>(`/reporters/${encodeURIComponent(name)}`, { method: 'DELETE' })
}
