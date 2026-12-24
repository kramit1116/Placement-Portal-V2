<template>
  <AppDialog :open="open" title="Your account" @close="$emit('close')">
    <div v-if="user" class="stack">
      <dl class="facts">
        <dt>Name</dt>
        <dd>{{ user.name }}</dd>
        <dt>Email</dt>
        <dd>{{ user.email }}</dd>
        <dt>Account</dt>
        <dd>{{ roleName }}</dd>
      </dl>

      <div v-if="pwa.canInstall" class="install">
        <p>Put the portal on your home screen. It then opens like any other app.</p>
        <button type="button" class="button" @click="install">Install</button>
      </div>

      <p v-if="user.is_demo" class="muted">This demo account is shared, so its name and password stay as they are.</p>
      <form v-else class="form" @submit.prevent="changePassword">
        <h3>Change your password</h3>
        <AlertBox :message="problem" type="danger" />
        <label class="field half">
          <span>Current password</span>
          <input v-model="form.current_password" type="password" autocomplete="current-password" maxlength="128" required />
        </label>
        <label class="field half">
          <span>New password</span>
          <input v-model="form.new_password" type="password" autocomplete="new-password" minlength="8" maxlength="128" required />
          <small>At least 8 characters</small>
        </label>
        <div><button class="button" :disabled="saving">{{ saving ? 'Saving' : 'Change password' }}</button></div>
      </form>
    </div>
    <template #footer>
      <button type="button" class="button" @click="leave">Log out</button>
    </template>
  </AppDialog>
</template>

<script>
import AlertBox from './AlertBox.vue'
import AppDialog from './AppDialog.vue'
import { apiFetch, logout, saveAuth, session } from '../services/api'
import { tell } from '../services/notes'
import { install, pwa } from '../services/pwa'

const emptyForm = () => ({ current_password: '', new_password: '' })

export default {
  name: 'AccountDialog',
  components: { AlertBox, AppDialog },
  props: {
    open: { type: Boolean, default: false },
  },
  emits: ['close'],
  data() {
    return { session, pwa, form: emptyForm(), problem: '', saving: false }
  },
  computed: {
    user() {
      return this.session.auth?.user
    },
    roleName() {
      return { admin: 'Placement office', company: 'Company', student: 'Student' }[this.user.role]
    },
  },
  watch: {
    open() {
      this.form = emptyForm()
      this.problem = ''
    },
  },
  methods: {
    install,
    async changePassword() {
      this.saving = true
      this.problem = ''
      try {
        saveAuth(await apiFetch('/auth/password', { method: 'PUT', body: this.form }))
        this.$emit('close')
        tell('Your password is changed. Other devices have been logged out.')
      } catch (error) {
        this.problem = error.message
      } finally {
        this.saving = false
      }
    },
    async leave() {
      try {
        await logout()
      } catch {
        tell('You are offline. Log out again when you are back, to end the session on the server too.', { bad: true })
      }
    },
  },
}
</script>

<style scoped>
.install {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 12px 14px;
  border-radius: 6px;
  background: var(--stage-1);
}
</style>
