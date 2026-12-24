<template>
  <dialog ref="dialog" :class="{ side, wide }" :aria-labelledby="titleId" @close="$emit('close')" @cancel="onCancel"
    @mousedown="onMouseDown" @click="onClick">
    <div v-if="open" class="inside">
      <header>
        <h2 :id="titleId">{{ title }}</h2>
        <button class="shut" type="button" aria-label="Close" @click="$emit('close')"><AppIcon name="close" /></button>
      </header>
      <div class="content"><slot /></div>
      <footer v-if="$slots.footer"><slot name="footer" /></footer>
    </div>
  </dialog>
</template>

<script>
import AppIcon from './AppIcon.vue'

let lastId = 0

export default {
  name: 'AppDialog',
  components: { AppIcon },
  props: {
    open: { type: Boolean, default: false },
    title: { type: String, default: '' },
    side: { type: Boolean, default: false },
    wide: { type: Boolean, default: false },
  },
  emits: ['close'],
  data() {
    return { titleId: `dialog-${++lastId}`, pressedOutside: false }
  },
  watch: {
    open: 'follow',
  },
  mounted() {
    this.follow()
  },
  beforeUnmount() {
    if (this.$refs.dialog.open) this.$refs.dialog.close()
  },
  methods: {
    follow() {
      const { dialog } = this.$refs
      // The browser keeps the focus inside, closes on Escape and gives the focus back.
      if (this.open && !dialog.open) this.$nextTick(() => this.open && !dialog.open && dialog.showModal())
      else if (!this.open && dialog.open) dialog.close()
    },
    onCancel(event) {
      event.preventDefault()
      this.$emit('close')
    },
    onMouseDown(event) {
      this.pressedOutside = event.target === this.$refs.dialog
    },
    onClick(event) {
      // Only a click that began and ended outside. Selecting text in a field and letting go outside does not count.
      if (this.pressedOutside && event.target === this.$refs.dialog) this.$emit('close')
    },
  },
}
</script>

<style scoped>
dialog {
  width: min(560px, calc(100vw - 32px));
  max-height: min(860px, calc(100dvh - 32px));
  padding: 0;
  border: 0;
  border-radius: 10px;
  background: var(--sheet);
  color: var(--ink);
  box-shadow: 0 24px 60px rgb(18 38 43 / 0.32);
  overflow: hidden;
}

dialog.wide {
  width: min(760px, calc(100vw - 32px));
}

dialog::backdrop {
  background: rgb(18 38 43 / 0.45);
}

dialog[open] {
  display: flex;
  animation: rise 160ms cubic-bezier(0.2, 0.7, 0.3, 1);
}

dialog.side {
  width: min(480px, 100vw);
  height: 100dvh;
  max-height: none;
  margin: 0 0 0 auto;
  border-radius: 0;
}

dialog.side[open] {
  animation-name: slide;
}

.inside {
  display: flex;
  flex-direction: column;
  width: 100%;
  min-height: 0;
}

header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 14px 12px 12px 20px;
  border-bottom: 1px solid var(--line);
}

.shut {
  display: grid;
  place-items: center;
  width: 40px;
  height: 40px;
  border: 0;
  border-radius: 6px;
  background: none;
}

.shut:hover {
  background: var(--canvas);
}

.content {
  flex: 1;
  min-height: 0;
  padding: 20px;
  overflow-y: auto;
  overscroll-behavior: contain;
}

footer {
  display: flex;
  flex-wrap: wrap;
  justify-content: flex-end;
  gap: 8px;
  padding: 12px 20px calc(12px + var(--safe-bottom));
  border-top: 1px solid var(--line);
}

@keyframes rise {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
}

@keyframes slide {
  from {
    transform: translateX(40px);
    opacity: 0;
  }
}

@media (max-width: 620px) {
  dialog,
  dialog.wide,
  dialog.side {
    width: 100vw;
    max-width: none;
    height: auto;
    max-height: 92dvh;
    margin: auto 0 0;
    border-radius: 14px 14px 0 0;
  }

  dialog.side {
    height: 92dvh;
  }

  dialog.side[open] {
    animation-name: rise;
  }
}
</style>
