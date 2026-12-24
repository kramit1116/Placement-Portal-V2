<template>
  <div class="page">
    <div class="page-head">
      <div>
        <h1>{{ name }}</h1>
        <p v-if="dashboard">{{ summary }}</p>
      </div>
      <div class="actions">
        <button class="button button-quiet" type="button" :disabled="loading" @click="reload()"><AppIcon name="refresh" />Refresh</button>
        <router-link class="button button-main" to="/company/drives?new=yes"><AppIcon name="plus" />New drive</router-link>
      </div>
    </div>

    <section v-if="!dashboard" class="sheet"><ListState :problem="problem" @retry="reload()" /></section>
    <div v-else class="columns">
      <section class="sheet" aria-labelledby="drives">
        <div class="sheet-head">
          <h2 id="drives">Drives and their candidates</h2>
          <router-link v-if="dashboard.drives.length" to="/company/drives">All drives</router-link>
        </div>
        <ul v-if="dashboard.drives.length" class="drives">
          <li v-for="drive in dashboard.drives" :key="drive.id">
            <div class="top">
              <router-link :to="`/company/drives/${drive.id}/applications`">{{ drive.job_title }}</router-link>
              <DriveStatus :drive="drive" />
            </div>
            <StageStrip v-if="drive.applicant_count" :counts="drive.stages" slim />
            <p v-else class="muted">{{ drive.status === 'pending' ? 'Students see it once the placement office has approved it.' : 'Nobody has applied yet.' }}</p>
          </li>
        </ul>
        <ListState v-else has-answer title="No drive yet">
          Describe a job, and the placement office opens it to the students.
          <template #action><router-link class="button" to="/company/drives?new=yes">Create your first drive</router-link></template>
        </ListState>
      </section>

      <div class="stack">
        <section class="sheet sheet-body" aria-label="Your season in numbers">
          <dl class="figures">
            <div><dt>drives</dt><dd>{{ dashboard.stats.total_drives }}</dd></div>
            <div><dt>applications</dt><dd>{{ dashboard.stats.total_applications }}</dd></div>
            <div><dt>shortlisted</dt><dd>{{ dashboard.stats.total_shortlisted }}</dd></div>
            <div><dt>placed</dt><dd>{{ dashboard.stats.total_placed }}</dd></div>
          </dl>
        </section>
        <section class="sheet" aria-labelledby="interviews">
          <div class="sheet-head"><h2 id="interviews">Interviews this week</h2></div>
          <AgendaList v-if="interviews.length" :items="interviews" />
          <ListState v-else has-answer title="No interviews planned">Move a candidate to Interview and choose a time.</ListState>
        </section>
      </div>
    </div>
  </div>
</template>

<script>
import AgendaList from '../components/AgendaList.vue'
import AppIcon from '../components/AppIcon.vue'
import DriveStatus from '../components/DriveStatus.vue'
import ListState from '../components/ListState.vue'
import StageStrip from '../components/StageStrip.vue'
import { session } from '../services/api'
import { count } from '../services/format'
import { page } from '../services/page'

export default {
  name: 'CompanyDashboardView',
  components: { AgendaList, AppIcon, DriveStatus, ListState, StageStrip },
  mixins: [page(() => '/company/dashboard')],
  computed: {
    dashboard() {
      return this.answer
    },
    name() {
      return session.auth?.user.name
    },
    summary() {
      const unread = this.dashboard.drives.reduce((sum, drive) => sum + (drive.stages.applied || 0), 0)
      return unread ? `${count(unread, 'application is', 'applications are')} waiting for a first look.` : 'Every application has been looked at.'
    },
    interviews() {
      return this.dashboard.interviews.map((item) => ({
        kind: 'interview',
        at: item.at,
        title: item.student_name,
        text: item.job_title,
        to: `/company/drives/${item.drive_id}/applications?open=${item.application_id}`,
      }))
    },
  },
}
</script>

<style scoped>
.drives > li {
  display: grid;
  gap: 8px;
  padding: 14px 16px 16px;
}

.drives > li + li {
  border-top: 1px solid var(--line);
}

.top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.top a {
  color: var(--ink);
  font-size: 1.0625rem;
  font-weight: 650;
  text-decoration-color: #9fb3b6;
}
</style>
