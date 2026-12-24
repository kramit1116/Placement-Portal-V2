<template>
  <a class="skip" href="#content">Skip to the content</a>
  <AppNavbar />
  <p v-if="!pwa.online" class="offline" role="status">
    You are offline. What you see may be old, and changes cannot be saved.
  </p>
  <main id="content" tabindex="-1">
    <router-view v-slot="{ Component }">
      <!-- A new person never sees the page of the one before. -->
      <component :is="Component" v-if="!needed || needed === role" :key="$route.path + (session.auth?.user.id || '')" />
    </router-view>
  </main>
  <AppNotes />
  <AppQuestion />
</template>

<script>
import AppNavbar from './components/AppNavbar.vue'
import AppNotes from './components/AppNotes.vue'
import AppQuestion from './components/AppQuestion.vue'
import { getDashboardRoute, getRole, session } from './services/api'
import { pwa } from './services/pwa'

export default {
  name: 'App',
  components: { AppNavbar, AppNotes, AppQuestion },
  data() {
    return { session, pwa }
  },
  computed: {
    needed() {
      return this.$route.meta.role
    },
    role() {
      return this.session.auth?.user.role
    },
  },
  watch: {
    // The session can end anywhere: blacklisted, expired, logged out in another tab.
    role(role) {
      if (this.needed && this.needed !== role) {
        if (!role) session.next = session.notice ? this.$route.fullPath : ''
        this.$router.replace(getDashboardRoute(getRole()))
      } else if (role && this.$route.meta.guest) {
        this.$router.replace(getDashboardRoute(role))
      }
    },
  },
}
</script>

<style scoped>
main {
  outline: none;
}

.skip {
  position: absolute;
  left: 8px;
  top: -60px;
  z-index: 50;
  padding: 10px 14px;
  background: var(--sheet);
  border-radius: 6px;
}

.skip:focus {
  top: 8px;
}

.offline {
  padding: 8px 16px;
  background: var(--soon);
  font-weight: 600;
  text-align: center;
}
</style>
