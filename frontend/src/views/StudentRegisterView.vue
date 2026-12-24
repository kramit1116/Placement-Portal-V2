<template>
  <div class="page narrow">
    <div class="page-head">
      <div>
        <h1>Register as a student</h1>
        <p>You can apply to drives as soon as you are registered.</p>
      </div>
    </div>
    <form class="sheet sheet-body form" @submit.prevent="submitForm">
      <AlertBox :message="message" type="danger" />
      <AlertBox v-if="meta.demo" type="warning"
        message="This is a demo, and other visitors can see what you type. Use made-up details. Everything is deleted tonight." />

      <label class="field half">
        <span>Name</span>
        <input v-model.trim="form.name" autocomplete="name" maxlength="100" required />
      </label>
      <label class="field half">
        <span>Roll number</span>
        <input v-model.trim="form.roll_no" autocomplete="off" maxlength="20" required />
      </label>
      <label class="field half">
        <span>Email</span>
        <input v-model.trim="form.email" type="email" autocomplete="username" maxlength="120" required />
      </label>
      <label class="field half">
        <span>Password</span>
        <input v-model="form.password" type="password" autocomplete="new-password" minlength="8" maxlength="128" required />
        <small>At least 8 characters</small>
      </label>
      <label class="field third">
        <span>Branch</span>
        <BranchSelect v-model="form.branch" required />
      </label>
      <label class="field third">
        <span>Year of study</span>
        <input v-model="form.year" type="number" min="1" max="6" inputmode="numeric" required />
      </label>
      <label class="field third">
        <span>CGPA</span>
        <input v-model="form.cgpa" type="number" step="0.01" min="0" max="10" inputmode="decimal" required />
      </label>
      <label class="field half">
        <span>Phone number (optional)</span>
        <input v-model.trim="form.phone" type="tel" autocomplete="tel" maxlength="15" />
      </label>
      <label class="field half">
        <span>Skills (optional)</span>
        <input v-model.trim="form.skills" maxlength="500" placeholder="Python, SQL, public speaking" />
      </label>
      <label class="field">
        <span>Education (optional)</span>
        <textarea v-model.trim="form.education" maxlength="1000" placeholder="12th, 10th and other degrees, with marks"></textarea>
      </label>
      <div class="actions">
        <button class="button button-main" :disabled="loading">{{ loading ? 'Registering' : 'Register' }}</button>
        <router-link class="button button-quiet" to="/login">I already have an account</router-link>
      </div>
    </form>
  </div>
</template>

<script>
import AlertBox from '../components/AlertBox.vue'
import BranchSelect from '../components/BranchSelect.vue'
import { apiFetch, meta, session } from '../services/api'

export default {
  name: 'StudentRegisterView',
  components: { AlertBox, BranchSelect },
  data() {
    return {
      meta,
      form: {
        name: '',
        email: '',
        password: '',
        roll_no: '',
        branch: '',
        cgpa: '',
        year: '',
        phone: '',
        skills: '',
        education: '',
      },
      message: '',
      loading: false,
    }
  },
  methods: {
    async submitForm() {
      this.loading = true
      this.message = ''
      try {
        await apiFetch('/auth/register/student', { method: 'POST', body: this.form })
        session.notice = 'You are registered. Log in with your email and password.'
        this.$router.push('/login')
      } catch (error) {
        this.message = error.message
      } finally {
        this.loading = false
      }
    },
  },
}
</script>

<style scoped>
.narrow {
  max-width: 760px;
}
</style>
