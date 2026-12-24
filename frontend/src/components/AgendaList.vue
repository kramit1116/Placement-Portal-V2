<template>
  <!-- Days with something in them, today first. -->
  <ol class="agenda">
    <li v-for="day in days" :key="day.name" :class="{ today: day.away === 0 }">
      <h3>{{ day.name }}</h3>
      <ul>
        <li v-for="item in day.items" :key="item.kind + item.at + item.title">
          <time class="number" :datetime="item.at">{{ clock(item.at) }}</time>
          <div>
            <router-link :to="item.to">{{ item.title }}</router-link>
            <small>{{ item.text }}</small>
          </div>
          <span class="tag" :class="{ 'tag-good': item.kind === 'interview', 'tag-soon': item.kind === 'deadline' && day.away <= 2 }">
            {{ item.kind === 'interview' ? 'Interview' : 'Last day to apply' }}
          </span>
        </li>
      </ul>
    </li>
  </ol>
</template>

<script>
import { daysAway, showClock, showDay } from '../services/format'

export default {
  name: 'AgendaList',
  props: {
    // { kind, at, title, text, to }
    items: { type: Array, required: true },
  },
  computed: {
    days() {
      const days = []
      for (const item of this.items) {
        const name = showDay(item.at)
        if (days.at(-1)?.name !== name) days.push({ name, away: daysAway(item.at), items: [] })
        days.at(-1).items.push(item)
      }
      return days
    },
  },
  methods: {
    clock: showClock,
  },
}
</script>

<style scoped>
.agenda > li {
  display: grid;
  grid-template-columns: 104px minmax(0, 1fr);
  gap: 0 16px;
  padding: 12px 16px;
}

.agenda > li + li {
  border-top: 1px solid var(--line);
}

.agenda > .today {
  background: var(--soon-pale);
}

h3 {
  padding-top: 2px;
}

ul {
  display: grid;
  gap: 10px;
}

ul li {
  display: grid;
  grid-template-columns: 74px minmax(0, 1fr) auto;
  gap: 0 12px;
  align-items: start;
}

time {
  padding-top: 1px;
  color: var(--muted);
}

.today time {
  color: var(--ink);
}

a {
  color: var(--ink);
  font-weight: 650;
  text-decoration-color: #9fb3b6;
}

small {
  display: block;
  color: var(--muted);
  font-size: 0.9375rem;
}

.today small {
  color: var(--ink);
}

.today .tag-soon {
  background: var(--soon);
}

@media (max-width: 620px) {
  .agenda > li {
    grid-template-columns: 1fr;
    gap: 8px;
  }

  ul li {
    grid-template-columns: 74px minmax(0, 1fr);
  }

  .tag {
    grid-column: 2;
    justify-self: start;
    margin-top: 3px;
  }
}
</style>
