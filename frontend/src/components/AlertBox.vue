<template>
  <p v-if="message" ref="box" class="alert" :class="`alert-${type}`" :role="type === 'danger' ? 'alert' : 'status'">
    {{ message }}
  </p>
</template>

<script>
export default {
  name: 'AlertBox',
  props: {
    message: {
      type: String,
      default: '',
    },
    type: {
      type: String,
      default: 'info',
    },
  },
  watch: {
    message(text) {
      // In a long form the button is far below the message.
      if (text) this.$nextTick(() => this.$refs.box?.scrollIntoView({ block: 'nearest' }))
    },
  },
}
</script>

<style scoped>
.alert {
  padding: 10px 14px;
  border-radius: 6px;
  background: var(--stage-1);
  font-weight: 600;
  scroll-margin: 80px;
}

.alert-danger {
  background: var(--stop-pale);
  color: #7d1a13;
}

.alert-warning {
  background: var(--soon-pale);
}
</style>
