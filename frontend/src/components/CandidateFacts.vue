<template>
  <!-- The student behind an application. -->
  <dl class="facts">
    <dt>Roll number</dt>
    <dd>{{ application.roll_no }}</dd>
    <dt>Studies</dt>
    <dd>{{ application.student_branch }}, {{ year }}</dd>
    <dt>CGPA</dt>
    <dd>{{ marks }}</dd>
    <dt>Skills</dt>
    <dd>{{ application.student_skills || 'None given' }}</dd>
    <template v-if="application.student_education">
      <dt>Education</dt>
      <dd class="words">{{ application.student_education }}</dd>
    </template>
    <dt>Email</dt>
    <dd><a :href="`mailto:${application.student_email}`">{{ application.student_email }}</a></dd>
    <template v-if="application.student_phone">
      <dt>Phone</dt>
      <dd><a :href="`tel:${application.student_phone}`">{{ application.student_phone }}</a></dd>
    </template>
    <dt>Applied</dt>
    <dd>{{ applied }}</dd>
    <dt>Resume</dt>
    <dd>
      <a v-if="application.resume_filename" :href="`/api/resumes/${application.student_id}`" target="_blank" rel="noopener">{{ application.resume_filename }}</a>
      <template v-else>Not uploaded</template>
    </dd>
  </dl>
</template>

<script>
import { showMarks, showTime, yearName } from '../services/format'

export default {
  name: 'CandidateFacts',
  props: {
    application: { type: Object, required: true },
  },
  computed: {
    year() {
      return yearName(this.application.student_year)
    },
    marks() {
      return showMarks(this.application.student_cgpa)
    },
    applied() {
      return showTime(this.application.applied_at)
    },
  },
}
</script>
