export interface Ticket {
  code: string
  title: string
  description: string
  status: string
  priority: string
  assignee: string
  category: string
  impact: string
  reporter: string
  location: string
  due_date: string | null
  created_at: string
  updated_at: string
}

export interface TicketInput {
  title: string
  description: string
  priority: string
  assignee: string
  category: string
  impact: string
  reporter: string
  location: string
  due_date: string | null
}

export const CATEGORIES = ['network', 'server', 'application', 'access', 'other']
export const IMPACTS = ['low', 'medium', 'high', 'critical']

export const TRANSITIONS: Record<string, string[]> = {
  open: ['in-progress'],
  'in-progress': ['resolved'],
  resolved: ['closed', 'in-progress'],
}

export function actionLabel(current: string, target: string): string {
  if (current === 'open' && target === 'in-progress') return 'Start'
  if (current === 'in-progress' && target === 'resolved') return 'Resolve'
  if (current === 'resolved' && target === 'closed') return 'Close'
  if (current === 'resolved' && target === 'in-progress') return 'Reopen'
  return target
}
