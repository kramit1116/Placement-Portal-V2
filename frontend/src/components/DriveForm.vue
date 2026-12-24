<template>
  <AppDialog :open="open" :title="drive ? 'Change the drive' : 'New drive'" wide @close="$emit('close')">
    <form id="drive-form" class="form" @submit.prevent="save">
      <AlertBox :message="message" type="danger" />
      <label class="field half">
        <span>Job title</span>
        <input v-model.trim="form.job_title" maxlength="100" required />
      </label>
      <label class="field half">
        <span>Salary (optional)</span>
        <input v-model.trim="form.salary" maxlength="50" placeholder="8 LPA" />
      </label>
      <label class="field">
        <span>What the job is</span>
        <textarea v-model.trim="form.job_description" maxlength="5000" rows="5" required></textarea>
      </label>
      <label class="field">
        <span>Skills (optional)</span>
        <input v-model.trim="form.required_skills" maxlength="500" placeholder="Python, SQL" />
      </label>
      <label class="field half">
        <span>Apply until (Indian time)</span>
        <input v-model="form.application_deadline" type="datetime-local" :min="now" required />
      </label>
      <label class="field quarter">
        <span>Lowest CGPA</span>
        <input v-model="form.min_cgpa" type="number" step="0.01" min="0" max="10" inputmode="decimal" />
      </label>
      <label class="field quarter">
        <span>From year</span>
        <select v-model.number="form.eligible_year">
          <option :value="0">Any</option>
          <option v-for="year in 5" :key="year" :value="year">{{ year }}</option>
        </select>
      </label>
      <fieldset>
        <legend class="legend">Branches that can apply</legend>
        <label class="check"><input v-model="allBranches" type="checkbox" />All branches</label>
        <div v-if="!allBranches" class="branches">
          <label v-for="branch in branches" :key="branch" class="check">
            <input v-model="chosen" type="checkbox" :value="branch" />{{ branch }}
          </label>
        </div>
      </fieldset>
    </form>
    <template #footer>
      <p class="hint note">The placement office approves a drive before students see it.</p>
      <button class="button button-main" form="drive-form" :disabled="saving">{{ saving ? 'Saving' : drive ? 'Save drive' : 'Create drive' }}</button>
    </template>
  </AppDialog>
</template>

<script>
import AlertBox from './AlertBox.vue'
import AppDialog from './AppDialog.vue'
import { apiFetch, meta } from '../services/api'
import { fromInput, listOf, toInput } from '../services/format'

const emptyForm = () => ({
  job_title: '',
  job_description: '',
  salary: '',
  application_deadline: '',
  min_cgpa: 0,
  eligible_year: 0,
  required_skills: '',
})

export default {
  name: 'DriveForm',
  components: { AlertBox, AppDialog },
  props: {
    open: { type: Boolean, default: false },
    drive: { type: Object, default: null },
  },
  emits: ['close', 'saved'],
  data() {
    return { form: emptyForm(), allBranches: true, chosen: [], message: '', saving: false, now: '' }
  },
  computed: {
    branches() {
      return [...new Set([...meta.branches, ...this.chosen])]
    },
  },
  watch: {
    open: {
      immediate: true,
      handler(open) {
        if (!open) return
        this.message = ''
        this.now = toInput(new Date().toISOString())
        this.form = emptyForm()
        this.chosen = []
        this.allBranches = true
        if (this.drive) {
          for (const field of Object.keys(this.form)) this.form[field] = this.drive[field] ?? this.form[field]
          this.form.application_deadline = toInput(this.drive.application_deadline)
          this.allBranches = (this.drive.eligible_branches || 'all').toLowerCase() === 'all'
          if (!this.allBranches) this.chosen = listOf(this.drive.eligible_branches)
        }
      },
    },
  },
  methods: {
    async save() {
      this.message = ''
      if (!this.allBranches && !this.chosen.length) {
        this.message = 'Choose at least one branch, or all of them.'
        return
      }
      this.saving = true
      try {
        const data = await apiFetch(this.drive ? `/company/drives/${this.drive.id}` : '/company/drives', {
          method: this.drive ? 'PUT' : 'POST',
          body: {
            ...this.form,
            application_deadline: fromInput(this.form.application_deadline),
            eligible_branches: this.allBranches ? 'all' : this.chosen.join(', '),
          },
        })
        this.$emit('saved', data)
      } catch (error) {
        this.message = error.message
      } finally {
        this.saving = false
      }
    },
  },
}
</script>

<style scoped>
fieldset {
  margin: 0;
  padding: 0;
  border: 0;
}

.branches {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(230px, 1fr));
  gap: 0 16px;
  padding-left: 26px;
}

.quarter {
  grid-column: span 3;
}

@media (min-width: 620px) {
  .form > .quarter {
    grid-column: span 1;
  }

  .form {
    grid-template-columns: repeat(4, minmax(0, 1fr));
  }

  .form > * {
    grid-column: span 4;
  }

  .form > .half {
    grid-column: span 2;
  }
}

.note {
  flex: 1 1 200px;
  align-self: center;
}
</style>
