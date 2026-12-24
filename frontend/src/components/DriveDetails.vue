<template>
  <!-- Everything about one drive, the same for the student and the placement office. -->
  <article class="drive">
    <p class="company">
      {{ drive.company_name }}<template v-if="drive.company_location">, {{ drive.company_location }}</template>
    </p>
    <dl class="facts">
      <dt>Salary</dt>
      <dd>{{ drive.salary || 'Not given' }}</dd>
      <dt>Apply until</dt>
      <dd>{{ time(drive.application_deadline) }}</dd>
      <dt>Open to</dt>
      <dd>{{ openTo }}</dd>
      <template v-if="skills.length">
        <dt>Skills</dt>
        <dd>
          <ul class="skills">
            <li v-for="skill in skills" :key="skill" class="tag">{{ skill }}</li>
          </ul>
        </dd>
      </template>
      <dt>Applied so far</dt>
      <dd>{{ drive.applicant_count }}</dd>
    </dl>
    <p class="words">{{ drive.job_description }}</p>
    <section v-if="drive.company_description" class="about">
      <h3>About {{ drive.company_name }}</h3>
      <p class="words">{{ drive.company_description }}</p>
      <p v-if="drive.company_website">
        <a :href="drive.company_website" target="_blank" rel="noopener noreferrer">{{ site }}</a>
      </p>
    </section>
  </article>
</template>

<script>
import { listOf, showTime, yearName } from '../services/format'

export default {
  name: 'DriveDetails',
  props: {
    drive: { type: Object, required: true },
  },
  computed: {
    skills() {
      return listOf(this.drive.required_skills)
    },
    openTo() {
      const { eligible_branches: branches, eligible_year: year, min_cgpa: cgpa } = this.drive
      return [
        !branches || branches.toLowerCase() === 'all' ? 'All branches' : branches,
        year ? `from ${yearName(year)}` : '',
        cgpa ? `CGPA ${cgpa} or more` : '',
      ]
        .filter(Boolean)
        .join(', ')
    },
    site() {
      return this.drive.company_website.replace(/^https?:\/\//, '')
    },
  },
  methods: {
    time: showTime,
  },
}
</script>

<style scoped>
.drive {
  display: grid;
  gap: 18px;
}

.company {
  font-size: 1.0625rem;
}

.skills {
  display: flex;
  flex-wrap: wrap;
  gap: 5px;
}

.about {
  display: grid;
  gap: 6px;
  padding-top: 16px;
  border-top: 1px solid var(--line);
}

.words {
  max-width: 68ch;
}
</style>
