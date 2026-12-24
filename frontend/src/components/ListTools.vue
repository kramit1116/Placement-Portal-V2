<template>
  <!-- Search, one filter, and how many things are left. -->
  <div class="tools">
    <label class="search">
      <span class="unseen">{{ hint }}</span>
      <AppIcon name="search" :size="18" />
      <input :value="search" type="search" :placeholder="hint" maxlength="100" @input="$emit('update:search', $event.target.value)" />
    </label>
    <label v-if="options">
      <span class="unseen">Show</span>
      <select :value="status" @change="$emit('update:status', $event.target.value)">
        <option value="">{{ all }}</option>
        <option v-for="(name, value) in options" :key="value" :value="value">{{ name }}</option>
      </select>
    </label>
    <span class="result number" role="status">{{ result }}</span>
  </div>
</template>

<script>
import AppIcon from './AppIcon.vue'

export default {
  name: 'ListTools',
  components: { AppIcon },
  props: {
    search: { type: String, default: '' },
    status: { type: String, default: '' },
    hint: { type: String, required: true },
    all: { type: String, default: 'All' },
    options: { type: Object, default: null },
    result: { type: String, default: '' },
  },
  emits: ['update:search', 'update:status'],
}
</script>
