<template>
  <div class="apply">
    <template v-if="drive.already_applied">
      <StageTrack :status="drive.application_status" />
      <router-link class="button" to="/student/applications">Your applications</router-link>
    </template>
    <template v-else>
      <p :class="{ muted: drive.eligible }">{{ drive.eligible ? deadline : drive.eligibility_message }}</p>
      <button class="button button-main" type="button" :disabled="!drive.eligible || busy" @click="$emit('apply')">
        {{ busy ? 'Applying' : 'Apply' }}
      </button>
    </template>
  </div>
</template>

<script>
import StageTrack from './StageTrack.vue'
import { showDeadline } from '../services/format'

export default {
  name: 'DriveApply',
  components: { StageTrack },
  props: {
    drive: { type: Object, required: true },
    busy: { type: Boolean, default: false },
  },
  emits: ['apply'],
  computed: {
    deadline() {
      return showDeadline(this.drive.application_deadline)
    },
  },
}
</script>

<style scoped>
.apply {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  width: 100%;
}

.apply .button {
  flex: none;
  min-width: 120px;
}
</style>
