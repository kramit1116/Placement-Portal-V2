<template>
  <div class="notes" role="status" aria-live="polite">
    <TransitionGroup name="note">
      <div v-for="note in notes" :key="note.id" class="note" :class="{ bad: note.bad }">
        <span>{{ note.text }}</span>
        <button v-if="note.undo" type="button" class="undo" @click="undo(note)">Undo</button>
        <button type="button" class="shut" aria-label="Hide this message" @click="dropNote(note.id)">
          <AppIcon name="close" :size="16" />
        </button>
      </div>
    </TransitionGroup>
  </div>
</template>

<script>
import AppIcon from './AppIcon.vue'
import { dropNote, notes } from '../services/notes'

export default {
  name: 'AppNotes',
  components: { AppIcon },
  data() {
    return { notes }
  },
  methods: {
    dropNote,
    undo(note) {
      dropNote(note.id)
      note.undo()
    },
  },
}
</script>

<style scoped>
.notes {
  position: fixed;
  left: 24px;
  bottom: 24px;
  z-index: 40;
  display: grid;
  gap: 8px;
  max-width: min(440px, calc(100vw - 32px));
}

.note {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 10px 8px 10px 16px;
  border-radius: 8px;
  background: var(--ink);
  color: #fff;
  box-shadow: 0 8px 24px rgb(18 38 43 / 0.25);
}

.note.bad {
  background: #7d1a13;
}

.note span {
  flex: 1;
}

.undo,
.shut {
  min-height: 32px;
  border: 0;
  border-radius: 5px;
  background: rgb(255 255 255 / 0.14);
  color: #fff;
  font-weight: 650;
}

.undo {
  padding: 2px 12px;
}

.shut {
  display: grid;
  place-items: center;
  width: 32px;
  background: none;
}

.note-enter-from,
.note-leave-to {
  opacity: 0;
  transform: translateY(8px);
}

.note-enter-active,
.note-leave-active {
  transition:
    opacity 160ms,
    transform 160ms;
}

@media (max-width: 760px) {
  .notes {
    left: 16px;
    right: 16px;
    bottom: calc(76px + var(--safe-bottom));
  }
}
</style>
