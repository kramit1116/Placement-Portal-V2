<template>
  <article>
    <h2>{{ mail.subject }}</h2>
    <dl class="facts">
      <dt>To</dt>
      <dd>{{ mail.recipient }}</dd>
      <dt>Written</dt>
      <dd>{{ time(mail.created_at) }}</dd>
      <dt>State</dt>
      <dd>{{ states[mail.status] }}</dd>
    </dl>
    <!-- The sandbox lets a mail show itself and nothing more. -->
    <iframe v-if="mail.html" :srcdoc="mail.html" sandbox="" title="The mail as it looks"></iframe>
    <p v-else class="words body">{{ mail.body }}</p>
  </article>
</template>

<script>
import { showTime } from '../services/format'

export default {
  name: 'MailLetter',
  props: {
    mail: { type: Object, required: true },
  },
  data() {
    return { states: { held: 'Written, not sent', sent: 'Sent', failed: 'Could not be delivered' } }
  },
  methods: {
    time: showTime,
  },
}
</script>

<style scoped>
article {
  display: grid;
  gap: 14px;
}

h2 {
  font-size: 1.25rem;
}

iframe,
.body {
  width: 100%;
  border: 0;
  border-top: 1px solid var(--line);
}

iframe {
  height: 620px;
}

.body {
  padding-top: 16px;
}
</style>
