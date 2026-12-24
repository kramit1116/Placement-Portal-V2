<template>
  <div class="page">
    <div class="page-head">
      <div>
        <h1>Your applications</h1>
        <p v-if="answer?.length">{{ summary }}</p>
      </div>
      <button class="button button-quiet" type="button" :disabled="loading" @click="reload()"><AppIcon name="refresh" />Refresh</button>
    </div>

    <section class="sheet">
      <table v-if="answer?.length" class="rows">
        <thead>
          <tr>
            <th>Drive</th>
            <th>Where it stands</th>
            <th>Applied</th>
            <th>Interview</th>
            <th>From the company</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="item in answer" :key="item.id">
            <td class="main">
              {{ item.job_title }}
              <small>{{ item.company_name }}<template v-if="item.drive_status === 'cancelled'">, drive cancelled</template></small>
            </td>
            <td class="plain"><StageTrack :status="item.status" /></td>
            <td data-label="Applied">{{ day(item.applied_at) }}</td>
            <td data-label="Interview" :class="{ nothing: !interview(item) }">
              <span v-if="interview(item)" :class="{ tag: isAhead(item), 'tag-soon': isAhead(item) }">{{ interview(item) }}</span>
            </td>
            <td class="plain words" :class="{ nothing: !item.feedback }">{{ item.feedback }}</td>
          </tr>
        </tbody>
      </table>
      <ListState v-else :has-answer="Boolean(answer)" :problem="problem" title="You have not applied yet" @retry="reload()">
        Every application you send shows up here, with the step it has reached.
        <template #action><router-link class="button" to="/student/drives">Look at the drives</router-link></template>
      </ListState>
    </section>
  </div>
</template>

<script>
import AppIcon from '../components/AppIcon.vue'
import ListState from '../components/ListState.vue'
import StageTrack from '../components/StageTrack.vue'
import { count, showDay, showTime } from '../services/format'
import { page } from '../services/page'

export default {
  name: 'StudentApplicationsView',
  components: { AppIcon, ListState, StageTrack },
  mixins: [page(() => '/student/applications')],
  computed: {
    summary() {
      const running = this.answer.filter((item) => !['rejected', 'placed'].includes(item.status)).length
      return `${count(this.answer.length, 'application')}, ${running || 'none'} still running.`
    },
  },
  methods: {
    day: showDay,
    isAhead(item) {
      return item.status === 'interview_scheduled' && new Date(item.interview_datetime) > new Date()
    },
    // The time of an interview that is no longer going to happen would only confuse.
    interview(item) {
      return ['interview_scheduled', 'selected', 'placed'].includes(item.status) ? showTime(item.interview_datetime) : ''
    },
  },
}
</script>
