<template>
  <div class="page">
    <div class="page-head">
      <div>
        <h1>{{ greeting }}</h1>
        <p v-if="dashboard">{{ summary }}</p>
      </div>
      <button class="button button-quiet" type="button" :disabled="loading" @click="reload()"><AppIcon name="refresh" />Refresh</button>
    </div>

    <section v-if="!dashboard" class="sheet"><ListState :problem="problem" @retry="reload()" /></section>
    <div v-else class="columns">
      <div class="stack">
        <section class="sheet" aria-labelledby="agenda">
          <div class="sheet-head"><h2 id="agenda">The next two weeks</h2></div>
          <AgendaList v-if="agenda.length" :items="agenda" />
          <ListState v-else has-answer title="Nothing planned">
            Interviews show up here, and the last days of drives you can still apply to.
          </ListState>
        </section>

        <section class="sheet" aria-labelledby="recent">
          <div class="sheet-head">
            <h2 id="recent">Your applications</h2>
            <router-link v-if="dashboard.applications.length" to="/student/applications">See all {{ dashboard.applications.length }}</router-link>
          </div>
          <ul v-if="dashboard.applications.length" class="recent">
            <li v-for="app in dashboard.applications.slice(0, 5)" :key="app.id">
              <div>
                <b>{{ app.job_title }}</b>
                <small>{{ app.company_name }}</small>
              </div>
              <StageTrack :status="app.status" />
            </li>
          </ul>
          <ListState v-else has-answer title="You have not applied yet">
            Open drives show at once whether you fit.
            <template #action><router-link class="button" to="/student/drives">Look at the drives</router-link></template>
          </ListState>
        </section>
      </div>

      <div class="stack">
        <section class="sheet sheet-body" aria-label="Your season in numbers">
          <dl class="figures">
            <div><dt>applied</dt><dd>{{ dashboard.stats.applications }}</dd></div>
            <div><dt>shortlisted</dt><dd>{{ dashboard.stats.shortlisted }}</dd></div>
            <div><dt>selected</dt><dd>{{ dashboard.stats.selected }}</dd></div>
            <div><dt>placed</dt><dd>{{ dashboard.stats.placements }}</dd></div>
          </dl>
        </section>

        <section v-if="!dashboard.profile.resume_filename" class="sheet sheet-body missing">
          <h2>You have no resume here yet</h2>
          <p>Companies open it from their list of candidates.</p>
          <router-link class="button" to="/student/profile">Upload your resume</router-link>
        </section>

        <section class="sheet" aria-labelledby="placements">
          <div class="sheet-head">
            <h2 id="placements">Placements</h2>
            <router-link v-if="dashboard.placements.length" to="/student/placements">Letters</router-link>
          </div>
          <ul v-if="dashboard.placements.length" class="recent">
            <li v-for="item in dashboard.placements" :key="item.id">
              <div>
                <b>{{ item.job_title }}</b>
                <small>{{ item.company_name }}</small>
              </div>
              <span>{{ item.salary }}</span>
            </li>
          </ul>
          <ListState v-else has-answer title="No placement yet">When a company places you, it is written down here.</ListState>
        </section>

        <section class="sheet sheet-body export" aria-labelledby="export">
          <h2 id="export">Your applications as a file</h2>
          <p class="muted">A CSV file that opens in Excel or Google Sheets.</p>
          <div class="actions">
            <button class="button" type="button" :disabled="exporting" @click="startExport">
              <AppIcon name="file" />{{ exporting ? 'Making the file' : 'Make the CSV file' }}
            </button>
            <button v-if="exportFilename" class="button button-main" type="button" @click="downloadExport">
              <AppIcon name="download" />Download
            </button>
          </div>
          <p v-if="exportNote" role="status">{{ exportNote }}</p>
        </section>
      </div>
    </div>
  </div>
</template>

<script>
import AgendaList from '../components/AgendaList.vue'
import AppIcon from '../components/AppIcon.vue'
import ListState from '../components/ListState.vue'
import StageTrack from '../components/StageTrack.vue'
import { apiFetch, downloadFile, session } from '../services/api'
import { count } from '../services/format'
import { tell } from '../services/notes'
import { page } from '../services/page'

export default {
  name: 'StudentDashboardView',
  components: { AgendaList, AppIcon, ListState, StageTrack },
  mixins: [page(() => '/student/dashboard')],
  data() {
    return {
      exporting: false,
      exportNote: '',
      exportFilename: '',
      exportTimer: null,
    }
  },
  computed: {
    dashboard() {
      return this.answer
    },
    greeting() {
      return `Hello, ${(session.auth?.user.name || '').split(' ')[0]}`
    },
    summary() {
      const interviews = this.dashboard.agenda.filter((item) => item.kind === 'interview').length
      const deadlines = this.dashboard.agenda.length - interviews
      if (!interviews && !deadlines) return 'Nothing is waiting for you.'
      return [interviews && count(interviews, 'interview'), deadlines && `${count(deadlines, 'drive')} you can still apply to`]
        .filter(Boolean)
        .join(' and ')
        .concat(' in the next two weeks.')
    },
    agenda() {
      return this.dashboard.agenda.map((item) => ({
        kind: item.kind,
        at: item.at,
        title: item.job_title,
        text: item.company_name,
        to: item.kind === 'interview' ? '/student/applications' : `/student/drives?open=${item.drive_id}`,
      }))
    },
  },
  methods: {
    async startExport() {
      this.exporting = true
      this.exportNote = ''
      this.exportFilename = ''
      try {
        this.followExport(await apiFetch('/student/export/applications', { method: 'POST', body: {} }))
      } catch (error) {
        this.exporting = false
        this.exportNote = error.message
      }
    },
    // With a Celery worker the file takes a moment, without one it is ready at once.
    followExport(data, tries = 0) {
      if (data.status === 'pending' && tries < 20) {
        this.exportTimer = setTimeout(async () => {
          try {
            this.followExport({ task_id: data.task_id, ...(await apiFetch(`/student/export/${data.task_id}`)) }, tries + 1)
          } catch (error) {
            this.exporting = false
            this.exportNote = error.message
          }
        }, 1500)
        return
      }
      this.exporting = false
      this.exportFilename = data.status === 'done' ? data.filename : ''
      this.exportNote = {
        done: 'The file is ready.',
        failed: 'The file could not be made. Please try again.',
        pending: 'The worker that makes the file does not answer. Please try again later.',
      }[data.status]
    },
    async downloadExport() {
      try {
        await downloadFile(`/api/student/export/download/${this.exportFilename}`, this.exportFilename)
      } catch (error) {
        tell(error.message, { bad: true })
      }
    },
  },
  beforeUnmount() {
    clearTimeout(this.exportTimer)
  },
}
</script>

<style scoped>
.recent li {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 11px 16px;
}

.recent li + li {
  border-top: 1px solid var(--line);
}

.recent small {
  display: block;
  font-size: 0.9375rem;
  color: var(--muted);
}

.missing,
.export {
  display: grid;
  gap: 8px;
  justify-items: start;
}

.missing {
  background: var(--soon-pale);
  border-color: #ecd291;
}
</style>
