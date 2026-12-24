<template>
  <select :value="modelValue" @change="$emit('update:modelValue', $event.target.value)">
    <option value="" disabled>Choose a branch</option>
    <option v-for="branch in branches" :key="branch" :value="branch">{{ branch }}</option>
  </select>
</template>

<script>
import { meta } from '../services/api'

export default {
  name: 'BranchSelect',
  props: {
    modelValue: { type: String, default: '' },
  },
  emits: ['update:modelValue'],
  computed: {
    branches() {
      // A branch typed in an earlier version stays a choice for the person who has it.
      const known = meta.branches
      return this.modelValue && !known.includes(this.modelValue) ? [...known, this.modelValue] : known
    },
  },
}
</script>
