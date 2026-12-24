<template>
  <!-- What a list shows when it has nothing to show: still loading, no connection, or really empty. -->
  <div v-if="problem && !hasAnswer" class="state" role="alert">
    <h2>This could not be loaded</h2>
    <p>{{ problem }}</p>
    <button type="button" class="button" @click="$emit('retry')">Try again</button>
  </div>
  <div v-else-if="!hasAnswer" class="loading" role="status">
    <span class="unseen">Loading</span>
    <i v-for="line in lines" :key="line"></i>
  </div>
  <div v-else class="state">
    <h2>{{ title }}</h2>
    <p v-if="$slots.default"><slot /></p>
    <slot name="action" />
  </div>
</template>

<script>
export default {
  name: 'ListState',
  props: {
    hasAnswer: { type: Boolean, default: false },
    problem: { type: String, default: '' },
    title: { type: String, default: 'Nothing here yet' },
    lines: { type: Number, default: 5 },
  },
  emits: ['retry'],
}
</script>

<style scoped>
.state {
  display: grid;
  justify-items: start;
  gap: 8px;
  padding: 32px 20px 36px;
  max-width: 56ch;
}

.state p {
  color: var(--muted);
}

.state .button {
  margin-top: 6px;
}

.loading {
  display: grid;
  gap: 1px;
  /* A fast answer should not flash a skeleton first. */
  animation: appear 200ms 250ms backwards;
}

.loading i {
  height: 53px;
  background: linear-gradient(90deg, #e6ecec 0 34%, transparent 0) 16px 50% / 100% 12px no-repeat;
  border-top: 1px solid var(--line);
  animation: wait 1.2s infinite alternate ease-in-out;
}

.loading i:nth-child(odd) {
  background-size: 74% 12px;
}

@keyframes appear {
  from {
    opacity: 0;
  }
}

@keyframes wait {
  from {
    opacity: 1;
  }

  to {
    opacity: 0.5;
  }
}
</style>
