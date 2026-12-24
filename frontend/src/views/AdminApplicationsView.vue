<template>
  <div class="page">
    <div class="page-head">
      <div>
        <h1>Applications</h1>
        <p>Every application of this season, the latest change first.</p>
      </div>
      <button class="button button-quiet" type="button" :disabled="loading" @click="reload()"><AppIcon name="refresh" />Refresh</button>
    </div>

    <ListTools v-model:search="filters.search" v-model:status="filters.status" hint="Student, roll number, job or company" all="All stages"
      :options="stages" :result="answer ? `${found.length} of ${answer.length}` : ''" />

    <section class="sheet">
      <table v-if="rows.length" class="rows">
        <thead>
          <tr>
            <th>Student</th>
            <th>Drive</th>
            <th>Stage</th>
            <th>Interview</th>
            <th>Last change</th>
            <th>Resume</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="application in rows" :key="application.id">
            <td class="main">
              <button type="button" class="link-button" @click="open(application)">{{ application.student_name }}</button>
              <small>{{ application.roll_no }}</small>
            </td>
            <td data-label="Drive">{{ application.job_title }}<small class="under">{{ application.company_name }}</small></td>
            <td class="plain"><StageTrack :status="application.status" /></td>
            <td data-label="Interview" :class="{ nothing: !application.interview_datetime }">{{ time(application.interview_datetime) }}</td>
            <td data-label="Last change">{{ day(application.updated_at) }}</td>
            <td data-label="Resume">
              <a v-if="application.resume_filename" :href="`/api/resumes/${application.student_id}`" target="_blank" rel="noopener">
                Open<span class="unseen"> the resume of {{ application.student_name }}</span>
              </a>
              <span v-else class="muted">None</span>
            </td>
          </tr>
        </tbody>
      </table>
      <ListState v-else :has-answer="Boolean(answer)" :problem="problem" :title="isFiltered ? 'No application fits this search' : 'No application yet'" @retry="reload()">
        {{ isFiltered ? 'Try fewer letters, or show all of them.' : 'They show up here as soon as students apply.' }}
        <template v-if="isFiltered" #action><button class="button" type="button" @click="clearFilters">Show all applications</button></template>
      </ListState>
      <p v-if="more" class="show-more"><button class="button" type="button" @click="showMore">Show more ({{ more }} left)</button></p>
    </section>

    <AppDialog :open="Boolean(opened)" :title="opened?.student_name" side @close="open(null)">
      <div v-if="opened" class="stack">
        <div>
          <p><b>{{ opened.job_title }}</b> at {{ opened.company_name }}</p>
          <StageTrack :status="opened.status" />
        </div>
        <p v-if="opened.feedback" class="words">{{ opened.feedback }}</p>
        <CandidateFacts :application="opened" />
      </div>
    </AppDialog>
  </div>
</template>

<script>
import AppDialog from '../components/AppDialog.vue'
import AppIcon from '../components/AppIcon.vue'
import CandidateFacts from '../components/CandidateFacts.vue'
import ListState from '../components/ListState.vue'
import ListTools from '../components/ListTools.vue'
import StageTrack from '../components/StageTrack.vue'
import { STAGE_NAMES, matches, showDay, showTime } from '../services/format'
import { longList } from '../services/list'
import { filters, page } from '../services/page'

export default {
  name: 'AdminApplicationsView',
  components: { AppDialog, AppIcon, CandidateFacts, ListState, ListTools, StageTrack },
  mixins: [page(() => '/admin/applications'), filters(['search', 'status']), longList],
  data() {
    return { stages: STAGE_NAMES }
  },
  computed: {
    found() {
      return (this.answer || []).filter(
        (item) =>
          (!this.filters.status || item.status === this.filters.status) &&
          matches(item, this.filters.search, ['student_name', 'roll_no', 'job_title', 'company_name']),
      )
    },
  },
  methods: {
    day: showDay,
    time: showTime,
  },
}
</script>

<style scoped>
.under {
  display: block;
  color: var(--muted);
}
</style>
