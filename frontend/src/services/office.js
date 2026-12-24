import { apiFetch } from './api'
import { driveState } from './format'
import { ask, tell } from './notes'

// What the placement office can do with a company, a drive or a student right now. Only what makes sense is offered.
export function companyActions(company) {
  if (!company.is_active) return [{ action: 'unblacklist', name: 'Allow again' }]
  const block = { action: 'blacklist', name: 'Blacklist', stop: true }
  if (company.approval_status === 'pending') {
    return [{ action: 'approve', name: 'Approve', main: true }, { action: 'reject', name: 'Reject', stop: true }]
  }
  if (company.approval_status === 'rejected') return [{ action: 'approve', name: 'Approve' }, block]
  return [{ action: 'reject', name: 'Reject', stop: true }, block]
}

export function driveActions(drive) {
  switch (driveState(drive)) {
    case 'pending':
      return [{ action: 'approve', name: 'Approve', main: true }, { action: 'reject', name: 'Reject', stop: true }]
    case 'approved':
      return [{ action: 'close', name: 'Close' }, { action: 'reject', name: 'Reject', stop: true }]
    case 'rejected':
      return drive.deadline_passed ? [] : [{ action: 'approve', name: 'Approve' }]
    case 'closed':
      return drive.deadline_passed ? [] : [{ action: 'approve', name: 'Open again' }]
    default:
      return []
  }
}

export function studentActions(student) {
  return student.is_active
    ? [{ action: 'blacklist', name: 'Blacklist', stop: true }]
    : [{ action: 'unblacklist', name: 'Allow again' }]
}

const DONE = {
  approve: 'approved',
  reject: 'rejected',
  close: 'closed',
  blacklist: 'blacklisted',
  unblacklist: 'allowed again',
}

const QUESTIONS = {
  companies: {
    reject: { title: 'Reject', text: 'The company cannot log in, and its drives are cancelled until you approve it.', yes: 'Reject company' },
    blacklist: { title: 'Blacklist', text: 'The company is logged out at once and its drives are cancelled. You can allow it again later.', yes: 'Blacklist company' },
  },
  drives: {
    reject: { title: 'Reject', text: 'Students cannot see this drive. The company can change it and ask again.', yes: 'Reject drive' },
    close: { title: 'Close', text: 'Students can no longer apply. The candidates stay with the company.', yes: 'Close drive' },
  },
  students: {
    blacklist: { title: 'Blacklist', text: 'The student is logged out at once and cannot apply. You can allow the student again later.', yes: 'Blacklist student' },
  },
}

// Does it, after asking where it hurts somebody. Says true when something has changed.
export async function act(kind, item, action) {
  const name = item.name || item.job_title
  const question = QUESTIONS[kind][action]
  // A drive or company that nobody has approved yet can be refused without a second question.
  const isNew = item.approval_status === 'pending' || item.status === 'pending'
  if (question && !isNew) {
    const sure = await ask({ ...question, title: `${question.title} ${name}?`, danger: action !== 'close' })
    if (!sure) return false
  }
  try {
    await apiFetch(`/admin/${kind}/${item.id}/action`, { method: 'POST', body: { action } })
    tell(`${name} is ${DONE[action]}.`)
    return true
  } catch (error) {
    tell(error.message, { bad: true })
    return false
  }
}
