<template>
  <AppDialog :open="Boolean(application)" :title="application?.student_name" side @close="$emit('close')">
    <div v-if="application" class="stack">
      <form id="candidate-form" class="form" @submit.prevent="save">
        <AlertBox :message="message" type="danger" />
        <AlertBox v-if="!application.student_is_active" type="warning" message="The placement office has blacklisted this student." />
        <label class="field">
          <span>Stage</span>
          <select v-model="form.status">
            <option v-for="status in stages" :key="status" :value="status">{{ names[status] }}</option>
          </select>
        </label>
        <label v-if="form.status === 'interview_scheduled' || form.interview_datetime" class="field">
          <span>Interview (Indian time)</span>
          <input v-model="form.interview_datetime" type="datetime-local" :required="form.status === 'interview_scheduled'" />
        </label>
        <template v-if="form.status === 'placed'">
          <label class="field">
            <span>Job title</span>
            <input v-model.trim="form.job_title" maxlength="100" required />
          </label>
          <label class="field half">
            <span>Salary</span>
            <input v-model.trim="form.salary" maxlength="50" />
          </label>
          <label class="field half">
            <span>Joining date</span>
            <input v-model="form.joining_date" type="date" />
          </label>
        </template>
        <p v-else-if="application.placement" class="hint">The placement of this student is removed when you save.</p>
        <label class="field">
          <span>Note to the student</span>
          <textarea v-model.trim="form.feedback" maxlength="2000" rows="3"></textarea>
          <small>The student reads this next to the application.</small>
        </label>
      </form>
      <CandidateFacts :application="application" />
    </div>
    <template #footer>
      <button type="button" class="button" @click="$emit('close')">Go back</button>
      <button class="button button-main" form="candidate-form" :disabled="saving">{{ saving ? 'Saving' : 'Save' }}</button>
    </template>
  </AppDialog>
</template>

<script>
import AlertBox from './AlertBox.vue'
import AppDialog from './AppDialog.vue'
import CandidateFacts from './CandidateFacts.vue'
import { apiFetch } from '../services/api'
import { APPLICATION_STAGES, STAGE_NAMES, fromInput, toInput } from '../services/format'

export default {
  name: 'CandidateDialog',
  components: { AlertBox, AppDialog, CandidateFacts },
  props: {
    application: { type: Object, default: null },
    // The stage somebody dropped the card on, when that stage needs more than a drop.
    stage: { type: String, default: '' },
  },
  emits: ['close', 'saved', 'changed'],
  data() {
    return {
      stages: APPLICATION_STAGES,
      names: STAGE_NAMES,
      form: {},
      version: '',
      message: '',
      saving: false,
    }
  },
  watch: {
    'application.id': {
      immediate: true,
      handler(id) {
        if (id) this.fill(this.stage || this.application.status)
      },
    },
  },
  methods: {
    fill(status) {
      const { application } = this
      this.message = ''
      this.version = application.updated_at
      this.form = {
        status,
        interview_datetime: toInput(application.interview_datetime),
        job_title: application.placement?.job_title || application.job_title || '',
        salary: application.placement?.salary || application.salary || '',
        joining_date: application.placement?.joining_date || '',
        feedback: application.feedback || '',
      }
    },
    async save() {
      this.saving = true
      this.message = ''
      const { job_title, salary, joining_date, ...rest } = this.form
      const body = {
        ...rest,
        interview_datetime: fromInput(this.form.interview_datetime),
        updated_at: this.version,
        ...(this.form.status === 'placed' ? { job_title, salary, joining_date } : {}),
      }
      try {
        const data = await apiFetch(`/company/applications/${this.application.id}`, { method: 'PUT', body })
        this.$emit('saved', { application: data.application, message: `${data.application.student_name} is saved.` })
      } catch (error) {
        this.message = error.message
        if (error.data?.code === 'changed') {
          this.message = 'Somebody changed this application a moment ago. The newest state is on the board now, close this and look again.'
          this.$emit('changed')
        }
      } finally {
        this.saving = false
      }
    },
  },
}
</script>
