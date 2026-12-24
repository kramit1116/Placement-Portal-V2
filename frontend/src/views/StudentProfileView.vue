<template>
  <div class="page">
    <div class="page-head">
      <div>
        <h1>Your profile</h1>
        <p>Companies you apply to see all of this.</p>
      </div>
    </div>

    <section v-if="!form" class="sheet"><ListState :problem="problem" @retry="reload()" /></section>
    <div v-else class="columns">
      <form class="sheet sheet-body form" @submit.prevent="saveProfile">
        <AlertBox :message="message" type="danger" />
        <label class="field half">
          <span>Name</span>
          <input v-model.trim="form.name" maxlength="100" autocomplete="name" :disabled="form.is_demo" required />
        </label>
        <label class="field half">
          <span>Roll number</span>
          <input :value="form.roll_no" disabled />
        </label>
        <label class="field third">
          <span>Branch</span>
          <BranchSelect v-model="form.branch" :disabled="form.marks_locked" required />
        </label>
        <label class="field third">
          <span>Year of study</span>
          <input v-model="form.year" type="number" min="1" max="6" inputmode="numeric" :disabled="form.marks_locked" required />
        </label>
        <label class="field third">
          <span>CGPA</span>
          <input v-model="form.cgpa" type="number" step="0.01" min="0" max="10" inputmode="decimal" :disabled="form.marks_locked" required />
        </label>
        <p v-if="form.marks_locked" class="hint locked">
          <AppIcon name="lock" :size="17" />You have applied with this branch, year and CGPA. If one is wrong, the placement office can
          correct it.
        </p>
        <label class="field half">
          <span>Phone number</span>
          <input v-model.trim="form.phone" type="tel" autocomplete="tel" maxlength="15" />
        </label>
        <label class="field">
          <span>Skills</span>
          <textarea v-model.trim="form.skills" maxlength="500" rows="2" placeholder="Python, SQL, public speaking"></textarea>
          <small>Separate them with commas.</small>
        </label>
        <label class="field">
          <span>Education</span>
          <textarea v-model.trim="form.education" maxlength="1000" rows="4" placeholder="12th, 10th and other degrees, with marks"></textarea>
        </label>
        <div><button class="button button-main" :disabled="saving">{{ saving ? 'Saving' : 'Save profile' }}</button></div>
      </form>

      <section class="sheet" aria-labelledby="resume">
        <div class="sheet-head"><h2 id="resume">Resume</h2></div>
        <form class="sheet-body resume" @submit.prevent="uploadResume">
          <AlertBox :message="resumeProblem" type="danger" />
          <a v-if="answer.resume_filename" class="file" :href="`/api/resumes/${answer.id}`" target="_blank" rel="noopener">
            <AppIcon name="file" />{{ answer.resume_filename }}
          </a>
          <p v-else class="muted">You have not uploaded one yet.</p>
          <label class="field">
            <span>{{ answer.resume_filename ? 'Replace it with' : 'Choose a file' }}</span>
            <input ref="resumeFile" type="file" accept=".pdf,.doc,.docx" @change="chosen = $event.target.files[0]?.name || ''" />
            <small>PDF, DOC or DOCX, at most 2 MB.</small>
          </label>
          <p v-if="meta.demo" class="hint">Other visitors of the demo can open this file. Do not upload your real resume.</p>
          <button class="button" :disabled="!chosen || uploading">{{ uploading ? 'Uploading' : 'Upload' }}</button>
        </form>
      </section>
    </div>
  </div>
</template>

<script>
import AlertBox from '../components/AlertBox.vue'
import AppIcon from '../components/AppIcon.vue'
import BranchSelect from '../components/BranchSelect.vue'
import ListState from '../components/ListState.vue'
import { apiFetch, meta, refreshSession, remember } from '../services/api'
import { tell } from '../services/notes'
import { page } from '../services/page'

const LARGEST = 2 * 1024 * 1024

export default {
  name: 'StudentProfileView',
  components: { AlertBox, AppIcon, BranchSelect, ListState },
  mixins: [page(() => '/student/profile')],
  data() {
    return {
      meta,
      form: null,
      message: '',
      saving: false,
      chosen: '',
      resumeProblem: '',
      uploading: false,
    }
  },
  watch: {
    // News from the server never overwrites what somebody is typing.
    answer: {
      immediate: true,
      handler(profile, before) {
        if (!profile) return
        const untouched = !this.form || JSON.stringify(this.form) === JSON.stringify(before)
        if (untouched) this.form = { ...profile }
      },
    },
  },
  methods: {
    async saveProfile() {
      this.saving = true
      this.message = ''
      try {
        const data = await apiFetch('/student/profile', { method: 'PUT', body: this.form })
        this.form = { ...data.profile }
        remember(this.path, data.profile)
        refreshSession()
        tell('Your profile is saved.')
      } catch (error) {
        this.message = error.message
      } finally {
        this.saving = false
      }
    },
    async uploadResume() {
      const file = this.$refs.resumeFile.files[0]
      this.resumeProblem = ''
      if (!file) return
      if (file.size > LARGEST) {
        this.resumeProblem = 'The file can have at most 2 MB.'
        return
      }
      const formData = new FormData()
      formData.append('resume', file)
      this.uploading = true
      try {
        const data = await apiFetch('/student/profile/resume', { method: 'POST', body: formData })
        remember(this.path, { ...this.answer, resume_filename: data.filename })
        this.$refs.resumeFile.value = ''
        this.chosen = ''
        tell('Your resume is uploaded.')
      } catch (error) {
        this.resumeProblem = error.message
      } finally {
        this.uploading = false
      }
    },
  },
}
</script>

<style scoped>
.locked {
  display: flex;
  gap: 8px;
  margin-top: -6px;
}

.resume {
  display: grid;
  gap: 14px;
  justify-items: start;
}

.file {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  font-weight: 650;
  overflow-wrap: anywhere;
}

input[type='file'] {
  max-width: 100%;
}
</style>
