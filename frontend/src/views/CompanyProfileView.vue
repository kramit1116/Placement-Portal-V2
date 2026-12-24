<template>
  <div class="page">
    <div class="page-head">
      <div>
        <h1>Company profile</h1>
        <p>Students read this next to each of your drives.</p>
      </div>
    </div>
    <section v-if="!form" class="sheet"><ListState :problem="problem" @retry="reload()" /></section>
    <form v-else class="sheet sheet-body form narrow" @submit.prevent="saveProfile">
      <AlertBox :message="message" type="danger" />
      <label class="field half">
        <span>Company name</span>
        <input v-model.trim="form.name" maxlength="100" autocomplete="organization" :disabled="form.is_demo" required />
        <small v-if="form.is_demo">The demo account is shared, so its name stays.</small>
      </label>
      <label class="field half">
        <span>Email</span>
        <input :value="form.email" disabled />
      </label>
      <CompanyFields :value="form" />
      <div><button class="button button-main" :disabled="saving">{{ saving ? 'Saving' : 'Save profile' }}</button></div>
    </form>
  </div>
</template>

<script>
import AlertBox from '../components/AlertBox.vue'
import CompanyFields from '../components/CompanyFields.vue'
import ListState from '../components/ListState.vue'
import { apiFetch, refreshSession, remember } from '../services/api'
import { tell } from '../services/notes'
import { page } from '../services/page'

export default {
  name: 'CompanyProfileView',
  components: { AlertBox, CompanyFields, ListState },
  mixins: [page(() => '/company/profile')],
  data() {
    return { form: null, message: '', saving: false }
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
        const data = await apiFetch('/company/profile', { method: 'PUT', body: this.form })
        this.form = { ...data.company }
        remember(this.path, data.company)
        refreshSession()
        tell('The profile is saved.')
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
.narrow {
  max-width: 820px;
}
</style>
