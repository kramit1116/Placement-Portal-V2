<template>
  <!-- How many people stand at each stage. -->
  <ol class="strip" :class="{ slim }">
    <li v-for="(stage, index) in stages" :key="stage" :class="`depth-${index + 1}`">
      <component :is="to ? 'router-link' : 'span'" :to="to && to(stage)">
        <b class="number">{{ counts[stage] || 0 }}</b>
        <span>{{ names[stage] }}</span>
      </component>
    </li>
  </ol>
</template>

<script>
import { STAGES, STAGE_NAMES } from '../services/format'

export default {
  name: 'StageStrip',
  props: {
    counts: { type: Object, required: true },
    slim: { type: Boolean, default: false },
    to: { type: Function, default: null },
  },
  computed: {
    stages: () => STAGES,
    names: () => STAGE_NAMES,
  },
}
</script>

<style scoped>
.strip {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 2px;
  border-radius: var(--radius);
  overflow: hidden;
}

li > * {
  display: grid;
  align-content: end;
  height: 100%;
  min-height: 104px;
  padding: 12px 16px;
  color: var(--ink);
  text-decoration: none;
}

b {
  font-size: 2.25rem;
  line-height: 1;
  font-weight: 700;
  font-stretch: 85%;
}

li span {
  font-stretch: 88%;
}

.depth-1 {
  background: var(--stage-1);
}

.depth-2 {
  background: var(--stage-2);
}

.depth-3 {
  background: var(--stage-3);
}

.depth-4 {
  background: var(--stage-4);
}

.depth-5 {
  background: var(--stage-5);
}

.depth-4 > *,
.depth-5 > * {
  color: #fff;
}

a:hover {
  text-decoration: underline;
}

a:focus-visible {
  outline-offset: -5px;
  box-shadow: inset 0 0 0 2px var(--ink);
}

.slim {
  border-radius: 5px;
}

.slim li > * {
  display: flex;
  align-items: baseline;
  gap: 6px;
  min-height: 0;
  padding: 4px 10px;
  font-size: 0.875rem;
}

.slim b {
  font-size: 1rem;
}

@media (max-width: 620px) {
  li > * {
    min-height: 84px;
    padding: 10px 6px 8px 8px;
  }

  b {
    font-size: 1.625rem;
  }

  li span {
    font-size: 0.8125rem;
    font-stretch: 75%;
  }

  .slim li > * {
    display: grid;
    gap: 0;
    padding: 5px 7px;
  }

  .slim span {
    font-size: 0.75rem;
  }
}
</style>
