import { reactive } from 'vue'

export const pwa = reactive({ online: navigator.onLine, updated: false, canInstall: false })
let installPrompt = null

window.addEventListener('online', () => (pwa.online = true))
window.addEventListener('offline', () => (pwa.online = false))

window.addEventListener('beforeinstallprompt', (event) => {
  event.preventDefault()
  installPrompt = event
  pwa.canInstall = true
})
window.addEventListener('appinstalled', () => (pwa.canInstall = false))

export async function install() {
  installPrompt?.prompt()
  await installPrompt?.userChoice
  installPrompt = null
  pwa.canInstall = false
}

export async function startServiceWorker() {
  if (!('serviceWorker' in navigator) || import.meta.env.DEV) return
  const hadOne = Boolean(navigator.serviceWorker.controller)
  // A new version takes over by itself. The page that is open keeps running until the next change of view.
  navigator.serviceWorker.addEventListener('controllerchange', () => {
    if (hadOne) pwa.updated = true
  })
  try {
    const registration = await navigator.serviceWorker.register('/sw.js')
    // An installed app can stay open for days, so look for news when somebody returns to it.
    document.addEventListener('visibilitychange', () => {
      if (!document.hidden) registration.update().catch(() => {})
    })
  } catch {
    // The portal works without it, only not offline.
  }
}
