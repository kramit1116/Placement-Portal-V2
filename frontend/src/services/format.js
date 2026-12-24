// Everything people read or type here is Indian time, wherever their computer is.
const ZONE = 'Asia/Kolkata'
const DAY = 24 * 60 * 60 * 1000

const dayKey = new Intl.DateTimeFormat('en-CA', { timeZone: ZONE, dateStyle: 'short' })
const clock = new Intl.DateTimeFormat('en-IN', { timeZone: ZONE, hour: 'numeric', minute: '2-digit' })
const shortDay = new Intl.DateTimeFormat('en-IN', { timeZone: ZONE, weekday: 'short', day: 'numeric', month: 'short' })
const fullDay = new Intl.DateTimeFormat('en-IN', { timeZone: ZONE, day: 'numeric', month: 'short', year: 'numeric' })

// Whole days from today to that moment, counted by the calendar and not by hours.
export function daysAway(value) {
  return Math.round(
    (Date.parse(dayKey.format(new Date(value))) - Date.parse(dayKey.format(new Date()))) / DAY,
  )
}

export function showDay(value) {
  if (!value) return ''
  const days = daysAway(value)
  if (days === 0) return 'Today'
  if (days === 1) return 'Tomorrow'
  if (days === -1) return 'Yesterday'
  return Math.abs(days) < 180
    ? shortDay.format(new Date(value)).replace(',', '')
    : fullDay.format(new Date(value))
}

export function showClock(value) {
  return value ? clock.format(new Date(value)) : ''
}

export function showTime(value) {
  return value ? `${showDay(value)}, ${showClock(value)}` : ''
}

// A plain date such as a joining date, which has no time and no zone.
export function showDate(value) {
  return value ? fullDay.format(new Date(`${value}T12:00:00+05:30`)) : ''
}

export function showDeadline(value) {
  const days = daysAway(value)
  if (new Date(value) < new Date()) return `Closed ${showDay(value).replace(/^[TY]/, (c) => c.toLowerCase())}`
  if (days === 0) return `Closes today, ${showClock(value)}`
  if (days === 1) return `Closes tomorrow, ${showClock(value)}`
  return days < 8 ? `Closes in ${days} days` : `Closes ${showDay(value)}`
}

export function isUrgent(value) {
  return new Date(value) > new Date() && daysAway(value) <= 2
}

// What <input type="datetime-local"> wants and gives.
export function toInput(value) {
  if (!value) return ''
  return new Date(Date.parse(value) + 5.5 * 60 * 60 * 1000).toISOString().slice(0, 16)
}

export function fromInput(value) {
  if (!value) return ''
  const date = new Date(`${value.slice(0, 16)}:00+05:30`)
  return Number.isNaN(date.getTime()) ? '' : date.toISOString()
}

export function count(number, one, many = `${one}s`) {
  return `${number} ${number === 1 ? one : many}`
}

export function listOf(text) {
  return (text || '')
    .split(/[,\n]/)
    .map((item) => item.trim())
    .filter(Boolean)
}

// Does any of these fields contain every word that was typed?
export function matches(item, search, fields) {
  const text = fields.map((field) => item[field] || '').join(' ').toLowerCase()
  return search
    .toLowerCase()
    .split(/\s+/)
    .every((word) => text.includes(word))
}

export const STAGES = ['applied', 'shortlisted', 'interview_scheduled', 'selected', 'placed']

export const STAGE_NAMES = {
  applied: 'Applied',
  shortlisted: 'Shortlisted',
  interview_scheduled: 'Interview',
  selected: 'Selected',
  placed: 'Placed',
  rejected: 'Not selected',
}

export const DRIVE_STATUS_NAMES = {
  pending: 'Waiting for approval',
  approved: 'Open',
  rejected: 'Not approved',
  closed: 'Closed',
  cancelled: 'Cancelled',
}

// An approved drive whose deadline has passed is closed for everybody who looks at it.
export function driveState(drive) {
  return drive.status === 'approved' && drive.deadline_passed ? 'closed' : drive.status
}

// 9 and 8.65 are written 9.0 and 8.65, so that a column of them can be compared at a glance.
export function showMarks(cgpa) {
  return Number.isInteger(cgpa) ? cgpa.toFixed(1) : String(cgpa ?? '')
}

export function yearName(year) {
  return ['', '1st year', '2nd year', '3rd year'][year] || `${year}th year`
}

// The columns of the board: the five stages, and the way out.
export const APPLICATION_STAGES = [...STAGES, 'rejected']
