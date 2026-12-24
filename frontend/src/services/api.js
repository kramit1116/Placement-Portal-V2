import { reactive } from 'vue'

const STORAGE_KEY = 'placement_portal_auth'
const API_BASE = '/api'

// Who is logged in. The token itself is in a cookie that no script can read, this is only the name on the screen.
export const session = reactive({ auth: readAuth(), notice: '', next: '' })

// Facts about the portal that are the same for everybody. The build already knows whether it is the demo.
export const meta = reactive({ demo: __DEMO__, branches: [], ready: false })

function readAuth() {
  try {
    const auth = JSON.parse(localStorage.getItem(STORAGE_KEY))
    // Earlier versions kept the token here as well.
    return auth?.user && !auth.token ? auth : null
  } catch {
    return null
  }
}

export function getAuth() {
  return session.auth
}

export function saveAuth({ user, profile }) {
  if (session.auth?.user.id !== user.id) forgetAnswers()
  session.auth = { user, profile }
  session.notice = ''
  localStorage.setItem(STORAGE_KEY, JSON.stringify(session.auth))
}

export function clearAuth(notice = '') {
  session.auth = null
  session.notice = notice
  localStorage.removeItem(STORAGE_KEY)
  forgetAnswers()
}

// Another tab logged in or out.
window.addEventListener('storage', (event) => {
  if (event.key !== STORAGE_KEY && event.key !== null) return
  const auth = readAuth()
  if (auth?.user.id !== session.auth?.user.id) forgetAnswers()
  session.auth = auth
})

export function getRole() {
  return session.auth?.user.role || ''
}

export function getDashboardRoute(role) {
  return ['admin', 'company', 'student'].includes(role) ? `/${role}/dashboard` : '/login'
}

function csrfToken() {
  return document.cookie.match(/(?:^|; )csrf_access_token=([^;]*)/)?.[1] || ''
}

export async function apiFetch(path, options = {}) {
  const method = options.method || 'GET'
  const headers = { ...options.headers }
  if (method !== 'GET') headers['X-CSRF-TOKEN'] = csrfToken()

  let body = options.body
  if (body !== undefined && !(body instanceof FormData)) {
    headers['Content-Type'] = 'application/json'
    body = JSON.stringify(body)
  }

  let response
  try {
    response = await fetch(`${API_BASE}${path}`, { method, headers, body, credentials: 'same-origin' })
  } catch {
    throw { status: 0, message: 'No connection. Check your internet and try again.', data: {} }
  }

  let data
  try {
    data = await response.json()
  } catch {
    data = { message: 'The server did not answer properly. Please try again.' }
  }

  if (!response.ok) {
    leaveIfNeeded(response.status, data)
    throw { status: response.status, message: data.message || 'Request failed', data }
  }
  if (method !== 'GET') forgetOldAnswers()
  return data
}

function leaveIfNeeded(status, data) {
  if (!session.auth) return
  if (status === 401 && data.code === 'login_required') {
    clearAuth('Your session has ended. Please log in again.')
  } else if (status === 403 && ['blacklisted', 'pending', 'rejected'].includes(data.code)) {
    clearAuth(data.message)
  } else if (status === 403 && data.code === 'wrong_role') {
    // Another tab logged in as somebody else.
    refreshSession()
  }
}

export async function refreshSession() {
  if (!session.auth) return
  try {
    saveAuth(await apiFetch('/auth/me'))
  } catch {
    // Without a connection the name from last time stays on the screen. Everything else is handled in apiFetch.
  }
}

export async function loadMeta() {
  try {
    Object.assign(meta, await apiFetch('/auth/meta'), { ready: true })
  } catch {
    // The login page works without it.
  }
}

export async function logout() {
  try {
    await apiFetch('/auth/logout', { method: 'POST', body: {} })
  } finally {
    clearAuth()
  }
}

// ---- Answers that were already seen, so that a tab shows its list at once and then checks for news.

const answers = reactive({})
const waiting = {}

export function remembered(path) {
  return answers[path]
}

// What the server has just sent back after a change. A question asked before the change no longer counts.
export function remember(path, data) {
  delete waiting[path]
  answers[path] = data
}

// Something has changed, so every list that is not on the screen has to be asked for again before it is shown.
let onScreen = ''

export function showing(path) {
  onScreen = path
}

function forgetOldAnswers() {
  for (const path of Object.keys(answers)) if (path !== onScreen) delete answers[path]
  for (const path of Object.keys(waiting)) delete waiting[path]
}

function forgetAnswers() {
  for (const path of Object.keys(answers)) delete answers[path]
  for (const path of Object.keys(waiting)) delete waiting[path]
}

export function load(path) {
  if (!waiting[path]) {
    const request = apiFetch(path)
      .then((data) => {
        // An answer that arrives after logging out, or after a newer question, is thrown away.
        if (waiting[path] === request) answers[path] = data
        return data
      })
      .finally(() => {
        if (waiting[path] === request) delete waiting[path]
      })
    waiting[path] = request
  }
  return waiting[path]
}

// After a change, an answer that is still on its way may be from before it.
export function loadAgain(path) {
  delete waiting[path]
  return load(path)
}

// ---- Downloads

export async function downloadFile(path, filename) {
  let response
  try {
    response = await fetch(path, { credentials: 'same-origin' })
  } catch {
    throw { message: 'No connection. Check your internet and try again.' }
  }
  if (!response.ok) {
    const data = await response.json().catch(() => ({}))
    leaveIfNeeded(response.status, data)
    throw { message: data.message || 'Download failed' }
  }
  const url = URL.createObjectURL(await response.blob())
  const link = document.createElement('a')
  link.href = url
  link.download = filename
  document.body.appendChild(link)
  link.click()
  link.remove()
  setTimeout(() => URL.revokeObjectURL(url), 10000)
}

// ---- The demo

export const DEMO_ROLES = [
  { role: 'student', name: 'Student', text: 'Ananya, final year. Look at open drives, apply, and follow every application.' },
  { role: 'company', name: 'Company', text: 'Kaveri Systems. Post a drive and move candidates from applied to placed.' },
  { role: 'admin', name: 'Placement office', text: 'Approve companies and drives, see everybody, and read the mails.' },
]

export async function enterDemo(role) {
  saveAuth(await apiFetch('/auth/demo', { method: 'POST', body: { role } }))
}
