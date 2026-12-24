<template>
  <div class="buttons">
    <button v-for="item in actions" :key="item.action" type="button" class="button button-small"
      :class="{ 'button-main': item.main, 'button-stop': item.stop }" :disabled="disabled" @click="$emit('act', item.action)">
      {{ item.name }}<span class="unseen"> {{ about }}</span>
    </button>
  </div>
</template>

<script>
export default {
  name: 'ActionButtons',
  props: {
    actions: { type: Array, required: true },
    about: { type: String, default: '' },
    disabled: { type: Boolean, default: false },
  },
  emits: ['act'],
}
</script>

<style scoped>
.buttons {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}
</style>
