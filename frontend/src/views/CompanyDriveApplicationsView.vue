<template>
  <div class="page page-wide">
    <div class="page-head">
      <div>
        <router-link class="back" to="/company/drives"><AppIcon name="back" :size="16" />Drives</router-link>
        <h1>{{ drive?.job_title || 'Candidates' }}</h1>
        <p v-if="drive" class="about"><DriveStatus :drive="drive" /> {{ people }}</p>
      </div>
      <label v-if="applications.length" class="search">
        <span class="unseen">Find a candidate</span>
        <input v-model="filters.search" type="search" placeholder="Name, skill, branch or roll number" maxlength="100" />
      </label>
    </div>

    <section v-if="!applications.length" class="sheet">
      <ListState :has-answer="Boolean(answer)" :problem="problem" title="Nobody has applied yet" @retry="reload()">
        {{ drive?.status === 'pending' ? 'Students see this drive once the placement office has approved it.' : 'Every student who applies shows up here as a card.' }}
        <template #action><router-link class="button" to="/company/drives">All drives</router-link></template>
      </ListState>
    </section>

    <template v-else>
      <!-- On a phone one stage at a time. -->
      <div class="stages" role="tablist" aria-label="Stages">
        <button v-for="column in columns" :key="column.status" type="button" role="tab" :aria-selected="column.status === stage"
          @click="filters.stage = column.status">
          <b class="number">{{ column.items.length }}</b>{{ column.name }}
        </button>
      </div>

      <div class="board" :class="{ dragging }">
        <section v-for="(column, index) in columns" :key="column.status" :class="[`depth-${index + 1}`, { over: over === column.status, away: column.status !== stage }]"
          :aria-label="`${column.name}, ${column.items.length}`" @dragover="allowDrop($event, column.status)" @dragleave="leaveColumn($event)"
          @drop.prevent="drop(column.status)">
          <h2><span>{{ column.name }}</span><b class="number">{{ column.items.length }}</b></h2>
          <ul>
            <li v-for="item in column.items" :key="item.id" :style="{ viewTransitionName: `card-${item.id}` }" draggable="true"
              :class="{ held: dragging === item.id }" @dragstart="startDrag($event, item)" @dragend="endDrag">
              <button type="button" class="card" :data-card="item.id" :tabindex="item.id === reachable ? 0 : -1"
                aria-keyshortcuts="Shift+ArrowRight Shift+ArrowLeft Enter" @focus="focused = item.id" @keydown="onKey($event, item)"
                @click="openCard(item)">
                <span class="name">{{ item.student_name }}</span>
                <span class="cgpa number">{{ marks(item.student_cgpa) }}</span>
                <span class="line">{{ item.student_branch }}</span>
                <span v-if="!item.student_is_active" class="tag tag-stop">Blacklisted</span>
                <span v-else-if="column.status === 'interview_scheduled'" class="tag" :class="{ 'tag-soon': near(item) }">{{ time(item.interview_datetime) }}</span>
                <span v-else-if="column.status === 'placed' && item.placement?.joining_date" class="line">Joins {{ date(item.placement.joining_date) }}</span>
                <span v-else class="line skills">{{ item.student_skills }}</span>
              </button>
              <label class="mover">
                <span class="unseen">Move {{ item.student_name }} to</span>
                <select :value="item.status" @change="chooseStage($event, item)">
                  <option v-for="other in columns" :key="other.status" :value="other.status">{{ other.name }}</option>
                </select>
              </label>
            </li>
          </ul>
          <p v-if="!column.items.length" class="nobody">{{ filters.search ? 'No match' : 'Nobody' }}</p>
        </section>
      </div>
      <p class="help">
        Drag a card to another stage. With the keyboard: arrow keys go from card to card, <kbd>Shift</kbd> with
        <kbd>←</kbd> or <kbd>→</kbd> moves the card, <kbd>Enter</kbd> opens it.
      </p>
    </template>

    <p class="unseen" role="status">{{ said }}</p>
    <CandidateDialog :application="opened" :stage="wanted" @close="closeCard" @saved="saved" @changed="reload(true)" />
  </div>
</template>

<script>
import { nextTick } from 'vue'
import AppIcon from '../components/AppIcon.vue'
import CandidateDialog from '../components/CandidateDialog.vue'
import DriveStatus from '../components/DriveStatus.vue'
import ListState from '../components/ListState.vue'
import { apiFetch, remember } from '../services/api'
import { APPLICATION_STAGES, STAGE_NAMES, count, isUrgent, matches, showDate, showMarks, showTime } from '../services/format'
import { ask, glide, tell } from '../services/notes'
import { filters, page } from '../services/page'

export default {
  name: 'CompanyDriveApplicationsView',
  components: { AppIcon, CandidateDialog, DriveStatus, ListState },
  mixins: [page((view) => `/company/drives/${view.driveId}/applications`), filters(['search', 'stage'])],
  data() {
    return {
      driveId: this.$route.params.id,
      focused: 0,
      dragging: 0,
      over: '',
      openId: Number(this.$route.query.open) || 0,
      wanted: '',
      saving: new Set(),
      said: '',
    }
  },
  computed: {
    drive() {
      return this.answer?.drive
    },
    applications() {
      return this.answer?.applications || []
    },
    columns() {
      const found = this.applications.filter((item) =>
        matches(item, this.filters.search, ['student_name', 'student_skills', 'student_branch', 'roll_no']),
      )
      return APPLICATION_STAGES.map((status) => ({
        status,
        name: STAGE_NAMES[status],
        items: found.filter((item) => item.status === status).sort(this.order(status)),
      }))
    },
    stage() {
      return APPLICATION_STAGES.includes(this.filters.stage)
        ? this.filters.stage
        : this.columns.find((column) => column.items.length)?.status || 'applied'
    },
    // Tab goes to one card of the board, the arrow keys go on from there.
    reachable() {
      const ids = this.columns.flatMap((column) => column.items.map((item) => item.id))
      return ids.includes(this.focused) ? this.focused : ids[0]
    },
    opened() {
      return this.applications.find((item) => item.id === this.openId) || null
    },
    people() {
      return `${count(this.applications.length, 'candidate')}${this.drive.salary ? `, ${this.drive.salary}` : ''}`
    },
  },
  methods: {
    time: showTime,
    marks: showMarks,
    date: showDate,
    near: (item) => isUrgent(item.interview_datetime),
    order(status) {
      // Interviews by their time, everybody else with the best marks first.
      return status === 'interview_scheduled'
        ? (a, b) => (a.interview_datetime || '').localeCompare(b.interview_datetime || '')
        : (a, b) => b.student_cgpa - a.student_cgpa || a.student_name.localeCompare(b.student_name)
    },

    // ---- Opening a card
    openCard(item, wanted = '') {
      this.wanted = wanted
      this.openId = item.id
    },
    closeCard() {
      const id = this.openId
      this.openId = 0
      this.wanted = ''
      if (this.$route.query.open) this.$router.replace({ query: { ...this.$route.query, open: undefined } })
      this.focusCard(id)
    },
    async focusCard(id) {
      await nextTick()
      this.$el.querySelector(`[data-card="${id}"]`)?.focus({ preventScroll: true })
    },

    // ---- Moving a card
    put(application) {
      const applications = this.applications.map((item) => (item.id === application.id ? application : item))
      return glide(() => {
        remember(this.path, { ...this.answer, applications })
        return nextTick()
      })
    },
    async move(item, status, { quiet = false } = {}) {
      if (status === item.status || this.saving.has(item.id)) return
      const hasTime = item.interview_datetime && new Date(item.interview_datetime) > new Date()
      if (status === 'placed' || (status === 'interview_scheduled' && !hasTime)) {
        // These two need a time, or a salary and a joining date.
        this.openCard(item, status)
        return
      }
      if (item.status === 'placed') {
        const sure = await ask({
          title: `Take back the placement of ${item.student_name}?`,
          text: 'The salary and the joining date are removed, and the student no longer sees a placement.',
          yes: 'Take it back',
          danger: true,
        })
        if (!sure) return
      }

      const before = { ...item }
      this.saving.add(item.id)
      await this.put({ ...item, status })
      this.focusCard(item.id)
      try {
        const data = await apiFetch(`/company/applications/${item.id}`, {
          method: 'PUT',
          body: { status, updated_at: before.updated_at },
        })
        this.saving.delete(item.id)
        await this.put(data.application)
        this.focusCard(item.id)
        this.said = `${item.student_name} is now in ${STAGE_NAMES[status]}`
        if (!quiet) {
          const undo = before.status === 'placed' ? undefined : () => this.move(this.current(item.id), before.status, { quiet: true })
          tell(`${item.student_name} moved to ${STAGE_NAMES[status]}`, { undo })
        }
      } catch (error) {
        this.saving.delete(item.id)
        await this.put(before)
        tell(error.message, { bad: true })
        if (error.data?.code === 'changed') this.reload(true)
      }
    },
    current(id) {
      return this.applications.find((item) => item.id === id)
    },
    saved({ application, message }) {
      this.put(application)
      this.closeCard()
      tell(message)
    },
    chooseStage(event, item) {
      const status = event.target.value
      event.target.value = item.status
      this.move(item, status)
    },

    // ---- Keyboard
    onKey(event, item) {
      const sideways = { ArrowRight: 1, ArrowLeft: -1 }[event.key]
      const upwards = { ArrowDown: 1, ArrowUp: -1 }[event.key]
      if (!sideways && !upwards) return
      event.preventDefault()
      const place = this.columns.findIndex((column) => column.status === item.status)
      if (event.shiftKey) {
        const next = sideways && this.columns[place + sideways]
        if (next) this.move(item, next.status)
        return
      }
      const row = this.columns[place].items.findIndex((other) => other.id === item.id)
      if (upwards) {
        const next = this.columns[place].items[row + upwards]
        if (next) this.focusOn(next)
        return
      }
      for (let index = place + sideways; this.columns[index]; index += sideways) {
        const { items } = this.columns[index]
        if (items.length) return this.focusOn(items[Math.min(row, items.length - 1)])
      }
    },
    focusOn(item) {
      const card = this.$el.querySelector(`[data-card="${item.id}"]`)
      card?.focus()
      card?.scrollIntoView({ block: 'nearest', inline: 'nearest' })
    },

    // ---- Mouse
    startDrag(event, item) {
      event.dataTransfer.effectAllowed = 'move'
      event.dataTransfer.setData('text/plain', item.student_name)
      this.dragging = item.id
    },
    endDrag() {
      this.dragging = 0
      this.over = ''
    },
    allowDrop(event, status) {
      if (!this.dragging) return
      event.preventDefault()
      this.over = status
    },
    leaveColumn(event) {
      if (!event.currentTarget.contains(event.relatedTarget)) this.over = ''
    },
    drop(status) {
      const item = this.current(this.dragging)
      this.endDrag()
      if (item) this.move(item, status)
    },
  },
}
</script>

<style scoped>
.back {
  display: inline-flex;
  align-items: center;
  gap: 2px;
  min-height: 28px;
  text-decoration: none;
}

.about {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px;
  margin-top: 6px;
}

.search {
  flex: 0 1 320px;
}

.stages {
  display: none;
}

.board {
  position: relative; /* keeps the hidden labels inside, or they would widen the page */
  display: grid;
  grid-template-columns: repeat(6, minmax(196px, 1fr));
  gap: 10px;
  align-items: stretch;
  margin: 0 -24px;
  padding: 4px 24px 12px;
  overflow-x: auto;
}

section[class*='depth'] {
  --depth: #c3ced0;
  display: flex;
  flex-direction: column;
  min-height: 300px;
  padding-bottom: 12px;
  border-radius: 8px;
  background: #e6ecec;
  transition: background-color var(--quick);
}

.depth-1 {
  --depth: var(--stage-1) !important;
}

.depth-2 {
  --depth: var(--stage-2) !important;
}

.depth-3 {
  --depth: var(--stage-3) !important;
}

.depth-4 {
  --depth: var(--stage-4) !important;
}

.depth-5 {
  --depth: var(--stage-5) !important;
}

h2 {
  display: flex;
  justify-content: space-between;
  gap: 8px;
  padding: 9px 12px 8px;
  border-radius: 8px 8px 0 0;
  background: var(--depth);
  font-size: 1rem;
}

.depth-4 h2,
.depth-5 h2 {
  color: #fff;
}

section.over {
  background: #d3e4e4;
  box-shadow: inset 0 0 0 2px var(--act);
}

ul {
  display: grid;
  gap: 6px;
  padding: 8px 8px 0;
}

li {
  border: 1px solid var(--line);
  border-radius: 6px;
  background: var(--sheet);
  cursor: grab;
}

li.held {
  opacity: 0.45;
}

.card {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  gap: 1px 8px;
  width: 100%;
  padding: 8px 10px 9px;
  border: 0;
  border-radius: 6px;
  background: none;
  line-height: 1.3;
  text-align: left;
  cursor: inherit;
}

li:hover {
  border-color: #8ea2a6;
}

.name {
  font-weight: 650;
}

.cgpa {
  font-weight: 650;
}

.line {
  grid-column: 1 / -1;
  overflow: hidden;
  color: var(--muted);
  font-size: 0.875rem;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.card .tag {
  grid-column: 1 / -1;
  justify-self: start;
  max-width: 100%;
  margin-top: 4px;
  font-size: 0.8125rem;
  white-space: normal;
}

.mover {
  display: none;
}

.nobody {
  padding: 12px;
  color: var(--muted);
}

.help {
  margin-top: 6px;
  color: var(--muted);
  font-size: 0.9375rem;
}

kbd {
  padding: 1px 6px 0;
  border: 1px solid #b7c4c6;
  border-radius: 4px;
  background: var(--sheet);
  font: inherit;
  font-size: 0.875rem;
}

/* A finger cannot drag a card, so it gets a list to choose from. */
@media (hover: none), (max-width: 760px) {
  .mover {
    display: block;
    padding: 0 8px 8px;
  }

  .mover select {
    min-height: 40px;
    padding-block: 5px;
    border-color: #b7c4c6;
  }

  .help {
    display: none;
  }

  li {
    cursor: default;
  }
}

@media (max-width: 760px) {
  .search {
    flex: 1 1 100%;
  }

  .stages {
    display: flex;
    gap: 6px;
    margin: 0 -16px 12px;
    padding: 0 16px 4px;
    overflow-x: auto;
    scrollbar-width: none;
  }

  .stages button {
    display: grid;
    flex: none;
    min-width: 72px;
    padding: 6px 12px 7px;
    border: 1px solid var(--line);
    border-radius: 7px;
    background: var(--sheet);
    font-size: 0.9375rem;
    text-align: left;
    white-space: nowrap;
  }

  .stages b {
    font-size: 1.125rem;
    line-height: 1.2;
  }

  .stages button[aria-selected='true'] {
    border-color: var(--act);
    background: var(--act);
    color: #fff;
  }

  .board {
    display: block;
    margin: 0;
    padding: 0;
  }

  section.away {
    display: none;
  }

  section[class*='depth'] {
    min-height: 200px;
  }

  .card {
    padding: 11px 12px;
    font-size: 1.0625rem;
  }

  .line {
    font-size: 0.9375rem;
  }
}
</style>
