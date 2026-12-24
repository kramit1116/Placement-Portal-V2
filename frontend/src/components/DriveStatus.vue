<template>
  <span class="tag" :class="look">{{ name }}</span>
</template>

<script>
import { DRIVE_STATUS_NAMES, driveState, isUrgent, showDeadline } from '../services/format'

export default {
  name: 'DriveStatus',
  props: {
    drive: { type: Object, required: true },
  },
  computed: {
    state() {
      return driveState(this.drive)
    },
    name() {
      // For an open drive the interesting thing is how long it stays open.
      return this.state === 'approved' ? showDeadline(this.drive.application_deadline) : DRIVE_STATUS_NAMES[this.state]
    },
    look() {
      return {
        'tag-soon': this.state === 'pending' || (this.state === 'approved' && isUrgent(this.drive.application_deadline)),
        'tag-good': this.state === 'approved' && !isUrgent(this.drive.application_deadline),
        'tag-stop': ['rejected', 'cancelled'].includes(this.state),
      }
    },
  },
}
</script>
