<template>
  <div class="page">
    <div class="page-head">
      <div>
        <h1>Drives</h1>
        <p v-if="answer">{{ summary }}</p>
      </div>
    </div>

    <div class="tools">
      <label class="search">
        <span class="unseen">Search drives</span>
        <AppIcon name="search" :size="18" />
        <input v-model="filters.search" type="search" placeholder="Company, title, skill or city" maxlength="100" />
      </label>
      <label class="check"><input v-model="eligibleOnly" type="checkbox" />Only drives I fit</label>
    </div>

    <section v-if="!drives.length" class="sheet">
      <ListState :has-answer="Boolean(answer)" :problem="problem" :title="isFiltered ? 'No drive fits this search' : 'No drive is open right now'" @retry="reload()">
        {{ isFiltered ? 'Try fewer words, or look at all drives.' : 'New ones show up here as soon as the placement office has approved them.' }}
        <template v-if="isFiltered" #action><button class="button" type="button" @click="clearFilters">Show all drives</button></template>
      </ListState>
    </section>

    <div v-else class="split">
      <ul class="sheet list" aria-label="Open drives" @keydown="walk">
        <li v-for="drive in drives" :key="drive.id">
          <button type="button" :class="{ chosen: drive.id === shown?.id, misfit: !drive.eligible && !drive.already_applied }"
            :aria-current="drive.id === shown?.id" @click="open(drive)">
            <span class="title">{{ drive.job_title }}</span>
            <span class="salary">{{ drive.salary }}</span>
            <span class="company">{{ drive.company_name }}</span>
            <span class="state">
              <span v-if="drive.already_applied" class="tag tag-good">Applied</span>
              <span v-else-if="!drive.eligible" class="muted">Does not fit</span>
              <span v-else :class="{ tag: urgent(drive), 'tag-soon': urgent(drive) }">{{ deadline(drive) }}</span>
            </span>
          </button>
        </li>
      </ul>

      <!-- Next to the list on a wide screen, over it on a phone. -->
      <section v-if="wide && shown" class="sheet beside" aria-live="off" :aria-label="shown.job_title">
        <header>
          <h2>{{ shown.job_title }}</h2>
        </header>
        <DriveDetails :drive="shown" />
        <DriveApply :drive="shown" :busy="applying === shown.id" @apply="applyDrive(shown)" />
      </section>
    </div>

    <AppDialog v-if="!wide" :open="Boolean(opened)" :title="opened?.job_title" side @close="open(null)">
      <DriveDetails v-if="opened" :drive="opened" />
      <template v-if="opened" #footer>
        <DriveApply :drive="opened" :busy="applying === opened.id" @apply="applyDrive(opened)" />
      </template>
    </AppDialog>
  </div>
</template>

<script>
import AppDialog from '../components/AppDialog.vue'
import AppIcon from '../components/AppIcon.vue'
import DriveApply from '../components/DriveApply.vue'
import DriveDetails from '../components/DriveDetails.vue'
import ListState from '../components/ListState.vue'
import { apiFetch } from '../services/api'
import { count, isUrgent, matches, showDeadline } from '../services/format'
import { tell } from '../services/notes'
import { filters, page } from '../services/page'

const WIDE = window.matchMedia('(min-width: 900px)')

export default {
  name: 'StudentDrivesView',
  components: { AppDialog, AppIcon, DriveApply, DriveDetails, ListState },
  mixins: [page(() => '/student/drives'), filters(['search', 'fit'])],
  data() {
    return {
      wide: WIDE.matches,
      applying: 0,
    }
  },
  computed: {
    eligibleOnly: {
      get() {
        return this.filters.fit === 'yes'
      },
      set(value) {
        this.filters.fit = value ? 'yes' : ''
      },
    },
    drives() {
      return (this.answer || []).filter(
        (drive) =>
          (!this.eligibleOnly || drive.eligible) &&
          matches(drive, this.filters.search, ['company_name', 'job_title', 'job_description', 'required_skills', 'company_location']),
      )
    },
    opened() {
      return this.drives.find((drive) => drive.id === Number(this.$route.query.open)) || null
    },
    shown() {
      return this.opened || this.drives[0]
    },
    summary() {
      const open = this.answer.filter((drive) => drive.eligible && !drive.already_applied).length
      return `${count(this.answer.length, 'drive is', 'drives are')} open. You can still apply to ${open || 'none'}.`
    },
  },
  methods: {
    deadline: (drive) => showDeadline(drive.application_deadline),
    urgent: (drive) => isUrgent(drive.application_deadline),
    onWidth() {
      this.wide = WIDE.matches
    },
    open(drive) {
      const query = { ...this.$route.query }
      if (drive) query.open = drive.id
      else delete query.open
      this.$router.replace({ query })
    },
    // Up and down go through the list, and the details follow.
    walk(event) {
      const step = { ArrowDown: 1, ArrowUp: -1 }[event.key]
      if (!step) return
      const buttons = [...event.currentTarget.querySelectorAll('button')]
      const next = buttons.indexOf(document.activeElement) + step
      if (!buttons[next]) return
      event.preventDefault()
      buttons[next].focus()
      if (this.wide) this.open(this.drives[next])
    },
    async applyDrive(drive) {
      this.applying = drive.id
      try {
        await apiFetch(`/student/drives/${drive.id}/apply`, { method: 'POST', body: {} })
        tell(`You applied to ${drive.company_name} as ${drive.job_title}.`)
      } catch (error) {
        tell(error.message, { bad: true })
      } finally {
        await this.reload(true)
        this.applying = 0
      }
    },
  },
  mounted() {
    WIDE.addEventListener('change', this.onWidth)
  },
  beforeUnmount() {
    WIDE.removeEventListener('change', this.onWidth)
  },
}
</script>

<style scoped>
.split {
  display: grid;
  gap: 20px;
  align-items: start;
}

@media (min-width: 900px) {
  .split {
    grid-template-columns: minmax(300px, 2fr) minmax(0, 3fr);
  }
}

.list {
  overflow: hidden;
}

.list li + li {
  border-top: 1px solid var(--line);
}

.list button {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  gap: 1px 14px;
  width: 100%;
  padding: 11px 16px 11px 13px;
  border: 0;
  border-left: 4px solid transparent;
  background: none;
  text-align: left;
}

.list button:hover {
  background: #f7fafa;
}

.list button:focus-visible {
  outline-offset: -3px;
  box-shadow: none;
}

.title {
  font-weight: 650;
}

.salary,
.state {
  text-align: right;
}

.company,
.state {
  color: var(--muted);
  font-size: 0.9375rem;
}

.misfit .title,
.misfit .salary {
  color: var(--muted);
  font-weight: 500;
}

@media (min-width: 900px) {
  .list .chosen,
  .list .chosen:hover {
    border-left-color: var(--act);
    background: var(--stage-1);
  }

  .chosen .company,
  .chosen .state,
  .chosen .muted {
    color: var(--ink);
  }
}

.beside {
  position: sticky;
  top: 20px;
  display: grid;
  gap: 10px;
  max-height: calc(100vh - 40px);
  padding: 20px 24px 0;
  overflow-y: auto;
}

.beside h2 {
  font-size: 1.5rem;
  font-stretch: 92%;
}

.beside > :last-child {
  position: sticky;
  bottom: 0;
  width: calc(100% + 48px);
  margin: 8px -24px 0;
  padding: 14px 24px;
  border-top: 1px solid var(--line);
  background: var(--sheet);
}
</style>
