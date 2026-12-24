<template>
  <div class="page">
    <div class="page-head">
      <div>
        <h1>Placements</h1>
        <p>Where you have been placed, with a letter that confirms it.</p>
      </div>
      <button class="button button-quiet" type="button" :disabled="loading" @click="reload()"><AppIcon name="refresh" />Refresh</button>
    </div>

    <section class="sheet">
      <table v-if="answer?.length" class="rows">
        <thead>
          <tr>
            <th>Position</th>
            <th>Salary</th>
            <th>Joining date</th>
            <th class="right">Confirmation</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="item in answer" :key="item.id">
            <td class="main">{{ item.job_title }}<small>{{ item.company_name }}</small></td>
            <td data-label="Salary">{{ item.salary || 'Not given' }}</td>
            <td data-label="Joining date">{{ date(item.joining_date) || 'Not fixed yet' }}</td>
            <td class="plain">
              <div class="buttons">
                <button class="button button-small" type="button" @click="downloadConfirmation(item)">
                  <AppIcon name="download" :size="18" />Download the letter
                </button>
              </div>
            </td>
          </tr>
        </tbody>
      </table>
      <ListState v-else :has-answer="Boolean(answer)" :problem="problem" title="No placement yet" @retry="reload()">
        When a company places you, you find the salary, the joining date and a letter here.
        <template #action><router-link class="button" to="/student/applications">Your applications</router-link></template>
      </ListState>
    </section>
  </div>
</template>

<script>
import AppIcon from '../components/AppIcon.vue'
import ListState from '../components/ListState.vue'
import { downloadFile } from '../services/api'
import { showDate } from '../services/format'
import { tell } from '../services/notes'
import { page } from '../services/page'

export default {
  name: 'StudentPlacementsView',
  components: { AppIcon, ListState },
  mixins: [page(() => '/student/placements')],
  methods: {
    date: showDate,
    async downloadConfirmation(item) {
      try {
        await downloadFile(item.confirmation_url, `placement_confirmation_${item.id}.html`)
      } catch (error) {
        tell(error.message, { bad: true })
      }
    },
  },
}
</script>
