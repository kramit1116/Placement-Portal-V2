<template>
  <div class="page">
    <div class="page-head">
      <div>
        <h1>Mail</h1>
        <p v-if="answer">
          {{ answer.live ? 'Every mail the portal has sent, for 60 days.' : 'What the portal would have sent. No mail leaves this copy.' }}
        </p>
      </div>
      <div class="actions">
        <button class="button button-quiet" type="button" :disabled="loading" @click="reload()"><AppIcon name="refresh" />Refresh</button>
        <button class="button" type="button" :disabled="sending" @click="sendMonthlyReport"><AppIcon name="mail" />{{ sending ? 'Sending' : 'Send monthly report' }}</button>
      </div>
    </div>

    <ListTools v-if="mails.length" v-model:search="filters.search" hint="Person or subject" :result="`${found.length} of ${mails.length}`" />

    <section v-if="!found.length" class="sheet">
      <ListState :has-answer="Boolean(answer)" :problem="problem" :title="isFiltered ? 'No mail fits this search' : 'No mail yet'" @retry="reload()">
        {{ isFiltered ? 'Try fewer letters.' : 'Daily reminders, the monthly report and finished exports show up here.' }}
      </ListState>
    </section>
    <div v-else class="split">
      <ul class="sheet list" aria-label="Mails">
        <li v-for="mail in found" :key="mail.id">
          <button type="button" :class="{ chosen: mail.id === openId }" :aria-current="mail.id === openId" @click="read(mail.id)">
            <span class="subject">{{ mail.subject }}</span>
            <span class="muted">{{ mail.recipient }}</span>
            <span class="muted when">{{ time(mail.created_at) }}<b v-if="mail.status === 'failed'" class="tag tag-stop">Not delivered</b></span>
          </button>
        </li>
      </ul>
      <section v-if="wide" class="sheet letter" aria-label="The mail">
        <MailLetter v-if="letter" :mail="letter" />
        <p v-else class="muted wait">{{ openId ? 'Loading' : 'Choose a mail to read it.' }}</p>
      </section>
    </div>
    <AppDialog v-if="!wide" :open="Boolean(openId)" title="Mail" side @close="openId = 0">
      <MailLetter v-if="letter" :mail="letter" />
      <p v-else class="muted">Loading</p>
    </AppDialog>
  </div>
</template>

<script>
import AppDialog from '../components/AppDialog.vue'
import AppIcon from '../components/AppIcon.vue'
import ListState from '../components/ListState.vue'
import ListTools from '../components/ListTools.vue'
import MailLetter from '../components/MailLetter.vue'
import { apiFetch } from '../services/api'
import { matches, showTime } from '../services/format'
import { tell } from '../services/notes'
import { filters, page } from '../services/page'

const WIDE = window.matchMedia('(min-width: 900px)')

export default {
  name: 'AdminMailView',
  components: { AppDialog, AppIcon, ListState, ListTools, MailLetter },
  mixins: [page(() => '/admin/mail'), filters(['search'])],
  data() {
    return { wide: WIDE.matches, openId: 0, letter: null, sending: false }
  },
  computed: {
    mails() {
      return this.answer?.mails || []
    },
    found() {
      return this.mails.filter((mail) => matches(mail, this.filters.search, ['recipient', 'subject']))
    },
  },
  watch: {
    // On a wide screen there is room for the first one.
    mails: {
      immediate: true,
      handler(mails) {
        if (this.wide && !this.openId && mails.length) this.read(mails[0].id)
      },
    },
  },
  methods: {
    time: showTime,
    onWidth() {
      this.wide = WIDE.matches
    },
    async read(id) {
      this.openId = id
      this.letter = null
      try {
        const letter = await apiFetch(`/admin/mail/${id}`)
        if (this.openId === id) this.letter = letter
      } catch (error) {
        this.openId = 0
        tell(error.message, { bad: true })
      }
    },
    async sendMonthlyReport() {
      this.sending = true
      try {
        const data = await apiFetch('/admin/reports/monthly/send', { method: 'POST', body: {} })
        tell(data.message)
        await this.reload(true)
        if (this.wide && this.mails.length) this.read(this.mails[0].id)
      } catch (error) {
        tell(error.message, { bad: true })
      } finally {
        this.sending = false
      }
    },
  },
  mounted() {
    WIDE.addEventListener('change', this.onWidth)
  },
  beforeUnmount() {
    WIDE.removeEventListener('change', this.onWidth)
  },
}
</script>

<style scoped>
.split {
  display: grid;
  gap: 20px;
  align-items: start;
}

@media (min-width: 900px) {
  .split {
    grid-template-columns: minmax(300px, 2fr) minmax(0, 3fr);
  }

  .list {
    max-height: calc(100vh - 100px);
    overflow-y: auto;
  }

  .letter {
    position: sticky;
    top: 20px;
    padding: 20px 24px;
  }
}

.list li + li {
  border-top: 1px solid var(--line);
}

.list button {
  display: grid;
  width: 100%;
  padding: 10px 16px 10px 13px;
  border: 0;
  border-left: 4px solid transparent;
  background: none;
  text-align: left;
  overflow-wrap: anywhere;
}

.list button:hover {
  background: #f7fafa;
}

.list button:focus-visible {
  outline-offset: -3px;
  box-shadow: none;
}

.subject {
  font-weight: 650;
}

.list .muted {
  font-size: 0.9375rem;
}

.when {
  display: flex;
  justify-content: space-between;
  gap: 10px;
}

@media (min-width: 900px) {
  .list .chosen,
  .list .chosen:hover {
    border-left-color: var(--act);
    background: var(--stage-1);
  }

  .chosen .muted {
    color: var(--ink);
  }
}
</style>
