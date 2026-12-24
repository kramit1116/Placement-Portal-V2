<template>
  <div class="page">
    <div class="page-head">
      <div>
        <h1>Placement office</h1>
        <p v-if="stats">{{ summary }}</p>
      </div>
      <div class="actions">
        <button class="button button-quiet" type="button" :disabled="loading" @click="reload()"><AppIcon name="refresh" />Refresh</button>
        <button class="button" type="button" :disabled="reportLoading" @click="sendMonthlyReport">
          <AppIcon name="mail" />{{ reportLoading ? 'Sending' : 'Send monthly report' }}
        </button>
      </div>
    </div>

    <section v-if="!stats" class="sheet"><ListState :problem="problem" @retry="reload()" /></section>
    <div v-else class="stack">
      <section aria-label="Where the applications stand">
        <StageStrip :counts="stats.stages" :to="(status) => `/admin/applications?status=${status}`" />
        <p class="under">
          {{ stats.total_applications }} applications in all,
          <router-link to="/admin/applications?status=rejected">{{ stats.stages.rejected || 0 }} not selected</router-link>.
          {{ stats.placed_students }} of {{ stats.total_students }} students have a placement.
        </p>
      </section>

      <div class="columns">
        <section class="sheet" aria-labelledby="waiting">
          <div class="sheet-head"><h2 id="waiting">Waiting for your decision</h2></div>
          <ul v-if="stats.pending_companies + stats.pending_drives" class="waiting">
            <li v-for="company in stats.waiting.companies" :key="`c${company.id}`">
              <div>
                <router-link :to="`/admin/companies?open=${company.id}`">{{ company.name }}</router-link>
                <small>Company, {{ [company.industry, company.location].filter(Boolean).join(', ') || 'no details given' }}</small>
              </div>
              <ActionButtons :actions="companyActions(company)" :about="company.name" :disabled="busy" @act="decide('companies', company, $event)" />
            </li>
            <li v-for="drive in stats.waiting.drives" :key="`d${drive.id}`">
              <div>
                <router-link :to="`/admin/drives?open=${drive.id}`">{{ drive.job_title }}</router-link>
                <small>Drive of {{ drive.company_name }}, {{ drive.salary || 'no salary given' }}</small>
              </div>
              <ActionButtons :actions="driveActions(drive)" :about="drive.job_title" :disabled="busy" @act="decide('drives', drive, $event)" />
            </li>
            <li v-if="stats.pending_companies > 5"><router-link to="/admin/companies?status=pending">All {{ stats.pending_companies }} waiting companies</router-link></li>
            <li v-if="stats.pending_drives > 5"><router-link to="/admin/drives?status=pending">All {{ stats.pending_drives }} waiting drives</router-link></li>
          </ul>
          <ListState v-else has-answer title="Nothing is waiting">New companies and new drives show up here first.</ListState>
        </section>

        <div class="stack">
          <section class="sheet sheet-body" aria-label="The portal in numbers">
            <dl class="figures">
              <div><dt>students</dt><dd>{{ stats.total_students }}</dd></div>
              <div><dt>companies</dt><dd>{{ stats.total_companies }}</dd></div>
              <div><dt>drives</dt><dd>{{ stats.total_drives }}</dd></div>
            </dl>
          </section>
          <section class="sheet" aria-labelledby="branches">
            <div class="sheet-head"><h2 id="branches">Placed, by branch</h2></div>
            <ul v-if="stats.branches.length" class="branches">
              <li v-for="item in stats.branches" :key="item.branch">
                <router-link :to="`/admin/students?search=${encodeURIComponent(item.branch)}`">{{ item.branch }}</router-link>
                <span class="number"><b>{{ item.placed }}</b> of {{ item.students }}</span>
              </li>
            </ul>
            <ListState v-else has-answer title="No students yet">They register themselves on the login page.</ListState>
          </section>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import ActionButtons from '../components/ActionButtons.vue'
import AppIcon from '../components/AppIcon.vue'
import ListState from '../components/ListState.vue'
import StageStrip from '../components/StageStrip.vue'
import { apiFetch } from '../services/api'
import { count } from '../services/format'
import { tell } from '../services/notes'
import { act, companyActions, driveActions } from '../services/office'
import { page } from '../services/page'

export default {
  name: 'AdminDashboardView',
  components: { ActionButtons, AppIcon, ListState, StageStrip },
  mixins: [page(() => '/admin/dashboard')],
  data() {
    return {
      busy: false,
      reportLoading: false,
    }
  },
  computed: {
    stats() {
      return this.answer
    },
    summary() {
      const { pending_companies: companies, pending_drives: drives } = this.stats
      if (!companies && !drives) return 'Nothing is waiting for you.'
      return `${[companies && count(companies, 'company', 'companies'), drives && count(drives, 'drive')].filter(Boolean).join(' and ')} waiting for you.`
    },
  },
  methods: {
    companyActions,
    driveActions,
    async decide(kind, item, action) {
      this.busy = true
      if (await act(kind, item, action)) await this.reload(true)
      this.busy = false
    },
    async sendMonthlyReport() {
      this.reportLoading = true
      try {
        const data = await apiFetch('/admin/reports/monthly/send', { method: 'POST', body: {} })
        tell(data.message)
      } catch (error) {
        tell(error.message, { bad: true })
      } finally {
        this.reportLoading = false
      }
    },
  },
}
</script>

<style scoped>
.under {
  margin-top: 8px;
  color: var(--muted);
}

.waiting li {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 8px 16px;
  padding: 12px 16px;
}

.waiting li + li,
.branches li + li {
  border-top: 1px solid var(--line);
}

.waiting a {
  color: var(--ink);
  font-weight: 650;
  text-decoration-color: #9fb3b6;
}

.waiting small {
  display: block;
  color: var(--muted);
  font-size: 0.9375rem;
}

.branches li {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  padding: 8px 16px;
}

.branches a {
  color: var(--ink);
  text-decoration: none;
}

.branches a:hover {
  text-decoration: underline;
}

.branches span {
  color: var(--muted);
}

.branches b {
  color: var(--ink);
}
</style>
