import { reactive } from 'vue'

// Short messages at the edge of the screen, with an optional way back.
export const notes = reactive([])
let lastId = 0

export function tell(text, { undo, bad = false } = {}) {
  const note = { id: ++lastId, text, undo, bad }
  notes.push(note)
  if (notes.length > 3) notes.shift()
  setTimeout(() => dropNote(note.id), undo || bad ? 8000 : 4500)
}

export function dropNote(id) {
  const place = notes.findIndex((note) => note.id === id)
  if (place >= 0) notes.splice(place, 1)
}

// "Are you sure?", as a promise of yes or no.
export const question = reactive({ open: false, title: '', text: '', yes: '', danger: false, answer: () => {} })

export function ask({ title, text = '', yes, danger = false }) {
  return new Promise((resolve) => {
    Object.assign(question, {
      open: true,
      title,
      text,
      yes,
      danger,
      answer(value) {
        question.open = false
        resolve(value)
      },
    })
  })
}

// Move things on the page and let the browser draw the way between. Without support, or for people who asked for less
// motion, the change is simply there.
export async function glide(change) {
  const calm = window.matchMedia('(prefers-reduced-motion: reduce)').matches
  if (calm || document.hidden || !document.startViewTransition) return change()
  try {
    await document.startViewTransition(change).updateCallbackDone
  } catch {
    // The change has happened, only its animation did not.
  }
}
