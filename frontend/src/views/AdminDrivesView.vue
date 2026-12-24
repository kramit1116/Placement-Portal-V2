<template>
  <div class="page">
    <div class="page-head">
      <div>
        <h1>Drives</h1>
        <p>Students see a drive once you have approved it, and until its last day.</p>
      </div>
    </div>

    <ListTools v-model:search="filters.search" v-model:status="filters.status" hint="Job, company or description" all="All drives"
      :options="statuses" :result="answer ? `${found.length} of ${answer.length}` : ''" />

    <section class="sheet">
      <table v-if="rows.length" class="rows">
        <thead>
          <tr>
            <th>Job</th>
            <th>Salary</th>
            <th>Status</th>
            <th>Apply until</th>
            <th class="right">Applied</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="drive in rows" :key="drive.id">
            <td class="main">
              <button type="button" class="link-button" @click="open(drive)">{{ drive.job_title }}</button>
              <small>{{ drive.company_name }}</small>
            </td>
            <td data-label="Salary" :class="{ nothing: !drive.salary }">{{ drive.salary }}</td>
            <td class="plain"><DriveStatus :drive="drive" /></td>
            <td data-label="Apply until">{{ time(drive.application_deadline) }}</td>
            <td class="right number" data-label="Applied">{{ drive.applicant_count }}</td>
            <td class="plain">
              <ActionButtons class="ends" :actions="driveActions(drive)" :about="drive.job_title" :disabled="busy" @act="run(drive, $event)" />
            </td>
          </tr>
        </tbody>
      </table>
      <ListState v-else :has-answer="Boolean(answer)" :problem="problem" :title="isFiltered ? 'No drive fits this search' : 'No drive yet'" @retry="reload()">
        {{ isFiltered ? 'Try fewer letters, or show all of them.' : 'Approved companies create them.' }}
        <template v-if="isFiltered" #action><button class="button" type="button" @click="clearFilters">Show all drives</button></template>
      </ListState>
      <p v-if="more" class="show-more"><button class="button" type="button" @click="showMore">Show more ({{ more }} left)</button></p>
    </section>

    <AppDialog :open="Boolean(opened)" :title="opened?.job_title" side @close="open(null)">
      <div v-if="opened" class="stack">
        <p><DriveStatus :drive="opened" /></p>
        <DriveDetails :drive="opened" />
      </div>
      <template v-if="opened && driveActions(opened).length" #footer>
        <ActionButtons :actions="driveActions(opened)" :disabled="busy" @act="run(opened, $event)" />
      </template>
    </AppDialog>
  </div>
</template>

<script>
import ActionButtons from '../components/ActionButtons.vue'
import AppDialog from '../components/AppDialog.vue'
import DriveDetails from '../components/DriveDetails.vue'
import DriveStatus from '../components/DriveStatus.vue'
import ListState from '../components/ListState.vue'
import ListTools from '../components/ListTools.vue'
import { DRIVE_STATUS_NAMES, driveState, matches, showTime } from '../services/format'
import { longList } from '../services/list'
import { act, driveActions } from '../services/office'
import { filters, page } from '../services/page'

export default {
  name: 'AdminDrivesView',
  components: { ActionButtons, AppDialog, DriveDetails, DriveStatus, ListState, ListTools },
  mixins: [page(() => '/admin/drives'), filters(['search', 'status']), longList],
  data() {
    return { statuses: DRIVE_STATUS_NAMES, busy: false }
  },
  computed: {
    found() {
      return (this.answer || []).filter(
        (drive) =>
          (!this.filters.status || driveState(drive) === this.filters.status) &&
          matches(drive, this.filters.search, ['job_title', 'company_name', 'job_description']),
      )
    },
  },
  methods: {
    driveActions,
    time: showTime,
    async run(drive, action) {
      this.busy = true
      if (await act('drives', drive, action)) await this.reload(true)
      this.busy = false
    },
  },
}
</script>
