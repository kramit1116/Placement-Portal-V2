<template>
  <div class="page">
    <div class="page-head">
      <div>
        <h1>Drives</h1>
        <p>Each drive is one job. Open it to see its candidates.</p>
      </div>
      <button class="button button-main" type="button" @click="startDrive(null)"><AppIcon name="plus" />New drive</button>
    </div>

    <section class="sheet">
      <table v-if="answer?.length" class="rows">
        <thead>
          <tr>
            <th>Job</th>
            <th>Status</th>
            <th>Apply until</th>
            <th class="right">Applied</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="drive in answer" :key="drive.id">
            <td class="main">
              <router-link :to="`/company/drives/${drive.id}/applications`">{{ drive.job_title }}</router-link>
              <small>{{ drive.salary }}</small>
            </td>
            <td class="plain"><DriveStatus :drive="drive" /></td>
            <td data-label="Apply until">{{ time(drive.application_deadline) }}</td>
            <td class="right number" data-label="Applied">{{ drive.applicant_count }}</td>
            <td class="plain">
              <div class="buttons">
                <router-link v-if="drive.applicant_count" class="button button-small" :to="`/company/drives/${drive.id}/applications`">Candidates</router-link>
                <button v-if="['pending', 'rejected'].includes(drive.status)" class="button button-small" type="button" @click="startDrive(drive)">Change</button>
                <button v-if="drive.status === 'approved'" class="button button-small" type="button" @click="driveAction(drive, 'close')">Close</button>
                <button v-if="!drive.applicant_count" class="button button-small button-stop" type="button" @click="driveAction(drive, 'remove')">Remove</button>
              </div>
            </td>
          </tr>
        </tbody>
      </table>
      <ListState v-else :has-answer="Boolean(answer)" :problem="problem" title="No drive yet" @retry="reload()">
        Describe a job, and the placement office opens it to the students.
        <template #action><button class="button" type="button" @click="startDrive(null)">Create your first drive</button></template>
      </ListState>
    </section>

    <DriveForm :open="formOpen" :drive="editing" @close="closeForm" @saved="saved" />
  </div>
</template>

<script>
import AppIcon from '../components/AppIcon.vue'
import DriveForm from '../components/DriveForm.vue'
import DriveStatus from '../components/DriveStatus.vue'
import ListState from '../components/ListState.vue'
import { apiFetch } from '../services/api'
import { showTime } from '../services/format'
import { ask, tell } from '../services/notes'
import { page } from '../services/page'

const QUESTIONS = {
  close: {
    title: 'Close this drive?',
    text: 'Students can no longer apply. The candidates you already have stay on the board. Only the placement office can open it again.',
    yes: 'Close drive',
  },
  remove: { title: 'Remove this drive?', text: 'Nobody has applied to it. It cannot be brought back.', yes: 'Remove drive', danger: true },
}

export default {
  name: 'CompanyDrivesView',
  components: { AppIcon, DriveForm, DriveStatus, ListState },
  mixins: [page(() => '/company/drives')],
  data() {
    return {
      formOpen: this.$route.query.new === 'yes',
      editing: null,
    }
  },
  methods: {
    time: showTime,
    startDrive(drive) {
      this.editing = drive
      this.formOpen = true
    },
    closeForm() {
      this.formOpen = false
      if (this.$route.query.new) this.$router.replace({ query: {} })
    },
    saved(data) {
      this.closeForm()
      tell(data.message)
      this.reload(true)
    },
    async driveAction(drive, action) {
      if (!(await ask(QUESTIONS[action]))) return
      try {
        const data = await apiFetch(`/company/drives/${drive.id}/action`, { method: 'POST', body: { action } })
        tell(data.message)
      } catch (error) {
        tell(error.message, { bad: true })
      }
      this.reload(true)
    },
  },
}
</script>
