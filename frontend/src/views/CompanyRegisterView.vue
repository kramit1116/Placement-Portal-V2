<template>
  <div class="page narrow">
    <div class="page-head">
      <div>
        <h1>Register a company</h1>
        <p>The placement office looks at every company first. You can log in once it has said yes.</p>
      </div>
    </div>
    <form class="sheet sheet-body form" @submit.prevent="submitForm">
      <AlertBox :message="message" type="danger" />
      <AlertBox v-if="meta.demo" type="warning"
        message="This is a demo, and other visitors can see what you type. Use made-up details. Everything is deleted tonight." />

      <label class="field">
        <span>Company name</span>
        <input v-model.trim="form.name" autocomplete="organization" maxlength="100" required />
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
      <CompanyFields :value="form" />
      <div class="actions">
        <button class="button button-main" :disabled="loading">{{ loading ? 'Registering' : 'Register' }}</button>
        <router-link class="button button-quiet" to="/login">We already have an account</router-link>
      </div>
    </form>
  </div>
</template>

<script>
import AlertBox from '../components/AlertBox.vue'
import CompanyFields from '../components/CompanyFields.vue'
import { apiFetch, meta, session } from '../services/api'

export default {
  name: 'CompanyRegisterView',
  components: { AlertBox, CompanyFields },
  data() {
    return {
      meta,
      form: {
        name: '',
        email: '',
        password: '',
        industry: '',
        location: '',
        hr_contact: '',
        website: '',
        description: '',
      },
      loading: false,
      message: '',
    }
  },
  methods: {
    async submitForm() {
      this.loading = true
      this.message = ''
      try {
        await apiFetch('/auth/register/company', { method: 'POST', body: this.form })
        session.notice = 'Your company is registered. You can log in as soon as the placement office has approved it.'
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
