<template>
  <div class="login">
    <section class="intro">
      <h1>Placement Portal</h1>
      <p>
        Companies post their drives here, students of the college apply, and the placement office keeps the whole season in
        one place. Every application moves along these five steps.
      </p>
      <ol class="line">
        <li v-for="(stage, index) in stages" :key="stage" :class="`depth-${index + 1}`" :style="{ '--turn': index }">
          {{ names[stage] }}
        </li>
      </ol>
    </section>

    <div class="doors" :class="{ single: !meta.demo }">
      <section v-if="meta.demo" class="sheet demo" aria-labelledby="demo-title">
        <div class="sheet-head"><h2 id="demo-title">Look around in the demo</h2></div>
        <ul>
          <li v-for="item in demoRoles" :key="item.role">
            <button type="button" :disabled="Boolean(entering)" @click="demo(item.role)">
              <span>
                <b>{{ item.name }}</b>
                <small>{{ item.text }}</small>
              </span>
              <span class="go">{{ entering === item.role ? 'Opening' : 'Open' }}<AppIcon name="next" :size="16" /></span>
            </button>
          </li>
        </ul>
        <p class="foot">No password needed. All names are made up, and the demo starts afresh every night.</p>
      </section>

      <section class="sheet" aria-labelledby="login-title">
        <div class="sheet-head"><h2 id="login-title">Log in</h2></div>
        <form class="sheet-body form" @submit.prevent="submitLogin">
          <AlertBox :message="message || session.notice" :type="messageType" />
          <label class="field">
            <span>Email</span>
            <input v-model.trim="form.email" type="email" autocomplete="username" maxlength="120" required />
          </label>
          <label class="field">
            <span>Password</span>
            <input v-model="form.password" type="password" autocomplete="current-password" maxlength="128" required />
          </label>
          <button class="button button-main" :disabled="loading">{{ loading ? 'Logging in' : 'Log in' }}</button>
          <p>
            New here? Register <router-link to="/register/student">as a student</router-link> or
            <router-link to="/register/company">as a company</router-link>.
          </p>
        </form>
      </section>
    </div>
  </div>
</template>

<script>
import AlertBox from '../components/AlertBox.vue'
import AppIcon from '../components/AppIcon.vue'
import { DEMO_ROLES, apiFetch, enterDemo, getDashboardRoute, meta, saveAuth, session } from '../services/api'
import { STAGES, STAGE_NAMES } from '../services/format'

export default {
  name: 'LoginView',
  components: { AlertBox, AppIcon },
  data() {
    return {
      session,
      meta,
      demoRoles: DEMO_ROLES,
      stages: STAGES,
      names: STAGE_NAMES,
      form: {
        email: '',
        password: '',
      },
      message: '',
      messageType: 'info',
      loading: false,
      entering: '',
    }
  },
  methods: {
    async submitLogin() {
      this.loading = true
      this.message = ''
      try {
        const data = await apiFetch('/auth/login', {
          method: 'POST',
          body: this.form,
        })
        // Back to the page the person came from, if it is one of theirs.
        const next = session.next.startsWith(`/${data.user.role}/`) ? session.next : getDashboardRoute(data.user.role)
        session.next = ''
        saveAuth(data)
        this.$router.push(next)
      } catch (error) {
        this.message = error.message
        this.messageType = 'danger'
      } finally {
        this.loading = false
      }
    },
    async demo(role) {
      this.entering = role
      this.message = ''
      try {
        await enterDemo(role)
        this.$router.push(getDashboardRoute(role))
      } catch (error) {
        this.message = error.message
        this.messageType = 'danger'
      } finally {
        this.entering = ''
      }
    },
  },
}
</script>

<style scoped>
.login {
  max-width: 980px;
  margin: 0 auto;
  padding: 48px 24px 64px;
}

.intro h1 {
  font-size: clamp(2.25rem, 6vw, 3.75rem);
  line-height: 1;
  font-weight: 750;
  font-stretch: 86%;
  letter-spacing: -0.012em;
}

.intro p {
  max-width: 58ch;
  margin-top: 14px;
  font-size: 1.125rem;
  color: var(--muted);
}

.line {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 3px;
  margin: 30px 0 28px;
  border-radius: 8px;
  overflow: hidden;
}

.line li {
  padding: 11px 14px 10px;
  font-weight: 650;
  transform-origin: left;
  animation: grow 260ms calc(var(--turn) * 90ms) cubic-bezier(0.2, 0.7, 0.3, 1) backwards;
}

.depth-1 {
  background: var(--stage-1);
}

.depth-2 {
  background: var(--stage-2);
}

.depth-3 {
  background: var(--stage-3);
}

.depth-4 {
  background: var(--stage-4);
  color: #fff;
}

.depth-5 {
  background: var(--stage-5);
  color: #fff;
}

@keyframes grow {
  from {
    transform: scaleX(0);
  }
}

.doors {
  display: grid;
  gap: 20px;
  align-items: start;
}

@media (min-width: 800px) {
  .doors {
    grid-template-columns: minmax(0, 1.15fr) minmax(0, 1fr);
  }

  .doors.single {
    grid-template-columns: minmax(0, 460px);
  }
}

.demo li + li {
  border-top: 1px solid var(--line);
}

.demo button {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
  width: 100%;
  padding: 14px 16px;
  border: 0;
  background: none;
  text-align: left;
  transition: background-color var(--quick);
}

.demo button:hover {
  background: var(--stage-1);
}

.demo button:focus-visible {
  outline-offset: -3px;
}

.demo b {
  display: block;
  font-size: 1.0625rem;
}

.demo small {
  font-size: 0.9375rem;
  color: var(--muted);
}

.demo button:hover small {
  color: var(--ink);
}

.go {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  color: var(--act);
  font-weight: 650;
  transition: transform var(--quick);
}

.demo button:hover .go {
  transform: translateX(3px);
}

.foot {
  padding: 11px 16px;
  border-top: 1px solid var(--line);
  color: var(--muted);
  font-size: 0.9375rem;
}

@media (max-width: 620px) {
  .login {
    padding: 26px 16px 40px;
  }

  .intro p {
    font-size: 1rem;
  }

  .line {
    margin: 20px 0;
  }

  .line li {
    padding: 8px 7px 7px;
    font-size: 0.8125rem;
    font-stretch: 75%;
  }
}
</style>
