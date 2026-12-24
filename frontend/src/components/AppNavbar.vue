<template>
  <header>
    <div v-if="meta.demo && auth" class="demo">
      <p>Demo<span class="more">: made-up data, new every night</span></p>
      <div class="roles" role="group" aria-label="See the demo as">
        <button v-for="item in demoRoles" :key="item.role" type="button" :aria-pressed="item.role === role"
          :disabled="switching" @click="switchTo(item.role)">
          {{ item.name }}
        </button>
      </div>
    </div>

    <div class="bar">
      <router-link class="brand" to="/">
        <img src="/favicon.svg" alt="" width="30" height="30" />
        <span>Placement Portal</span>
      </router-link>

      <nav v-if="auth" aria-label="Main">
        <router-link v-for="item in items" :key="item.to" :to="item.to" :class="{ current: isCurrent(item) }"
          :aria-current="isCurrent(item) ? 'page' : undefined" @pointerenter="prepare(item)" @focus="prepare(item)">
          <AppIcon :name="item.icon" />
          <span class="label">{{ item.name }}</span>
          <span v-if="item.waiting" class="waiting number"><span class="unseen">, waiting: </span>{{ item.waiting }}</span>
        </router-link>
      </nav>

      <button v-if="auth" type="button" class="account" @click="accountOpen = true">
        <AppIcon name="person" />
        <span class="who">{{ auth.user.name }}</span>
        <span class="unseen">, your account</span>
      </button>
      <div v-else class="guest">
        <router-link v-if="$route.path !== '/login'" to="/login">Log in</router-link>
      </div>
    </div>

    <AccountDialog :open="accountOpen" @close="accountOpen = false" />
  </header>
</template>

<script>
import AccountDialog from './AccountDialog.vue'
import AppIcon from './AppIcon.vue'
import { DEMO_ROLES, enterDemo, load, meta, remembered, session } from '../services/api'
import { tell } from '../services/notes'

const ITEMS = {
  admin: [
    { to: '/admin/dashboard', name: 'Today', icon: 'today', data: '/admin/dashboard' },
    { to: '/admin/companies', name: 'Companies', icon: 'company', data: '/admin/companies', count: 'pending_companies' },
    { to: '/admin/drives', name: 'Drives', icon: 'drives', data: '/admin/drives', count: 'pending_drives' },
    { to: '/admin/students', name: 'Students', icon: 'people', data: '/admin/students' },
    { to: '/admin/applications', name: 'Applications', icon: 'list', data: '/admin/applications' },
    { to: '/admin/mail', name: 'Mail', icon: 'mail', data: '/admin/mail' },
  ],
  company: [
    { to: '/company/dashboard', name: 'Today', icon: 'today', data: '/company/dashboard' },
    { to: '/company/drives', name: 'Drives', icon: 'drives', data: '/company/dashboard' },
    { to: '/company/profile', name: 'Profile', icon: 'company', data: '/company/profile' },
  ],
  student: [
    { to: '/student/dashboard', name: 'Today', icon: 'today', data: '/student/dashboard' },
    { to: '/student/drives', name: 'Drives', icon: 'drives', data: '/student/drives' },
    { to: '/student/applications', name: 'Applications', icon: 'list', data: '/student/applications' },
    { to: '/student/placements', name: 'Placements', icon: 'placed', data: '/student/placements' },
    { to: '/student/profile', name: 'Profile', icon: 'person', data: '/student/profile' },
  ],
}

export default {
  name: 'AppNavbar',
  components: { AccountDialog, AppIcon },
  data() {
    return { session, meta, accountOpen: false, switching: false, demoRoles: DEMO_ROLES, lastFigures: {} }
  },
  computed: {
    auth() {
      return this.session.auth
    },
    role() {
      return this.auth?.user.role || ''
    },
    figures() {
      return this.role === 'admin' ? remembered('/admin/dashboard') : null
    },
    items() {
      return (ITEMS[this.role] || []).map((item) => ({ ...item, waiting: this.lastFigures[item.count] || 0 }))
    },
  },
  watch: {
    auth(auth) {
      if (!auth) this.accountOpen = false
    },
    // The numbers next to Companies and Drives. They are asked for again whenever something has changed.
    figures: {
      immediate: true,
      handler(figures) {
        if (figures) this.lastFigures = figures
        else if (this.role === 'admin') load('/admin/dashboard').catch(() => {})
      },
    },
  },
  methods: {
    isCurrent(item) {
      return this.$route.path.startsWith(item.to)
    },
    // The list is usually there before the click has ended.
    prepare(item) {
      if (!remembered(item.data)) load(item.data).catch(() => {})
    },
    async switchTo(role) {
      if (role === this.role) return
      this.switching = true
      try {
        await enterDemo(role)
      } catch (error) {
        tell(error.message, { bad: true })
      } finally {
        this.switching = false
      }
    },
  },
}
</script>

<style scoped>
header {
  background: var(--bar);
  color: #fff;
}

.demo {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 4px 14px;
  padding: 4px 16px;
  background: #062a31;
  font-size: 0.9375rem;
}

.roles {
  display: flex;
  gap: 2px;
}

.roles button {
  min-height: 30px;
  padding: 2px 12px;
  border: 0;
  border-radius: 5px;
  background: none;
  color: #c9e2e2;
}

.roles button:hover {
  background: rgb(255 255 255 / 0.1);
}

.roles button[aria-pressed='true'] {
  background: var(--soon);
  color: var(--ink);
  font-weight: 650;
}

.bar {
  display: flex;
  align-items: stretch;
  gap: 28px;
  min-height: 58px;
  padding: 0 24px;
}

.brand {
  display: flex;
  align-items: center;
  gap: 9px;
  color: #fff;
  font-size: 1.125rem;
  font-weight: 700;
  font-stretch: 92%;
  text-decoration: none;
  white-space: nowrap;
}

.brand img {
  border-radius: 6px;
  box-shadow: 0 0 0 1px rgb(255 255 255 / 0.18);
}

nav {
  display: flex;
  align-items: end;
  gap: 2px;
}

nav a {
  position: relative;
  display: flex;
  align-items: center;
  gap: 7px;
  height: 46px;
  padding: 0 15px;
  border-radius: 8px 8px 0 0;
  color: #cfe5e5;
  font-weight: 600;
  text-decoration: none;
}

nav a:hover {
  color: #fff;
  background: rgb(255 255 255 / 0.08);
}

/* The open tab is one piece with the page below it. */
nav a.current {
  background: var(--canvas);
  color: var(--ink);
  view-transition-name: tab;
}

nav a.current svg {
  color: var(--act);
}

nav a:focus-visible,
.account:focus-visible,
.brand:focus-visible {
  outline-offset: -4px;
  box-shadow: none;
}

.waiting {
  min-width: 21px;
  padding: 0 6px;
  border-radius: 10px;
  background: var(--soon);
  color: var(--ink);
  font-size: 0.8125rem;
  font-weight: 700;
  line-height: 21px;
  text-align: center;
}

.account {
  display: flex;
  align-items: center;
  gap: 8px;
  align-self: center;
  min-width: 0;
  min-height: 40px;
  margin-left: auto;
  padding: 4px 12px;
  border: 1px solid rgb(255 255 255 / 0.28);
  border-radius: 6px;
  background: none;
  color: #fff;
}

.account:hover {
  background: rgb(255 255 255 / 0.1);
}

.who {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.guest {
  align-self: center;
  margin-left: auto;
}

.guest a {
  color: #fff;
}

@media (max-width: 1060px) {
  .bar {
    gap: 14px;
    padding: 0 16px;
  }

  .brand span {
    display: none;
  }

  nav a {
    padding: 0 11px;
  }

  nav a svg {
    display: none;
  }
}

/* On a phone the tabs are where the thumb is. */
@media (max-width: 760px) {
  .bar {
    min-height: 52px;
  }

  .brand span {
    display: inline;
  }

  .who {
    max-width: 34vw;
  }

  .demo {
    justify-content: space-between;
  }

  .more {
    display: none;
  }

  .roles button {
    min-height: 34px;
    padding: 2px 10px;
  }

  nav {
    position: fixed;
    inset: auto 0 0;
    z-index: 30;
    align-items: stretch;
    gap: 0;
    padding: 0 4px var(--safe-bottom);
    background: var(--sheet);
    border-top: 1px solid var(--line);
  }

  nav a,
  nav a:hover {
    flex: 1 1 0;
    flex-direction: column;
    justify-content: center;
    gap: 1px;
    height: 60px;
    min-width: 0;
    padding: 4px 0 0;
    border-radius: 0;
    background: none;
    color: var(--muted);
    font-size: 0.8125rem;
    font-stretch: 78%;
  }

  nav a svg {
    display: block;
    width: 22px;
    height: 22px;
  }

  nav a.current {
    background: none;
    color: var(--act-dark);
    view-transition-name: none;
  }

  nav a.current::before {
    content: '';
    position: absolute;
    top: -1px;
    left: 20%;
    right: 20%;
    height: 3px;
    border-radius: 0 0 3px 3px;
    background: var(--act);
    view-transition-name: tab;
  }

  .waiting {
    position: absolute;
    top: 3px;
    left: calc(50% + 5px);
    min-width: 17px;
    padding: 0 4px;
    font-size: 0.6875rem;
    line-height: 17px;
  }
}
</style>

<style>
@media (max-width: 760px) {
  /* Room for the tabs at the bottom. */
  header:has(nav) ~ main {
    padding-bottom: calc(64px + var(--safe-bottom));
  }
}
</style>
