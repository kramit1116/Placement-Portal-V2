<template>
  <AppDialog :open="question.open" :title="question.title" @close="question.answer(false)">
    <p>{{ question.text }}</p>
    <template #footer>
      <button type="button" class="button" @click="question.answer(false)">Go back</button>
      <button type="button" class="button button-main" :class="{ 'button-stop': question.danger }" @click="question.answer(true)">
        {{ question.yes }}
      </button>
    </template>
  </AppDialog>
</template>

<script>
import AppDialog from './AppDialog.vue'
import { question } from '../services/notes'

export default {
  name: 'AppQuestion',
  components: { AppDialog },
  data() {
    return { question }
  },
}
</script>
