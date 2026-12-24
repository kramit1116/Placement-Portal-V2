<template>
  <!-- The five stages from applying to the job. The deeper the colour, the closer. -->
  <span class="track" :class="{ out: status === 'rejected' }">
    <span class="steps" aria-hidden="true">
      <i v-for="(stage, index) in stages" :key="stage" :class="{ done: index <= reached }" :style="{ '--depth': `var(--stage-${index + 1})` }"></i>
    </span>
    <span class="name">{{ name }}</span>
  </span>
</template>

<script>
import { STAGES, STAGE_NAMES } from '../services/format'

export default {
  name: 'StageTrack',
  props: {
    status: { type: String, required: true },
  },
  computed: {
    stages: () => STAGES,
    reached() {
      return STAGES.indexOf(this.status)
    },
    name() {
      return STAGE_NAMES[this.status]
    },
  },
}
</script>

<style scoped>
.track {
  display: inline-grid;
  gap: 4px;
  min-width: 118px;
  text-align: left;
}

.steps {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 2px;
}

i {
  height: 6px;
  background: #e2e8e8;
  transition: background-color 200ms;
}

i:first-child {
  border-radius: 3px 0 0 3px;
}

i:last-child {
  border-radius: 0 3px 3px 0;
}

i.done {
  background: var(--depth);
}

.name {
  font-size: 0.9375rem;
  font-weight: 600;
  line-height: 1.2;
}

.out i {
  height: 2px;
  margin: 2px 0;
}

.out .name {
  color: var(--muted);
}
</style>
