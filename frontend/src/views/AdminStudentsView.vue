<template>
  <div class="page">
    <div class="page-head">
      <div>
        <h1>Students</h1>
        <p>A blacklisted student is logged out at once and cannot apply.</p>
      </div>
    </div>

    <ListTools v-model:search="filters.search" v-model:status="filters.status" hint="Name, roll number, branch or email" all="All students"
      :options="statuses" :result="answer ? `${found.length} of ${answer.length}` : ''" />

    <section class="sheet">
      <table v-if="rows.length" class="rows">
        <thead>
          <tr>
            <th>Student</th>
            <th>Roll number</th>
            <th>Branch</th>
            <th class="right">CGPA</th>
            <th class="right">Applied</th>
            <th>Status</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="student in rows" :key="student.id">
            <td class="main"><button type="button" class="link-button" @click="open(student)">{{ student.name }}</button></td>
            <td class="number" data-label="Roll number">{{ student.roll_no }}</td>
            <td data-label="Branch">{{ student.branch }}, {{ year(student.year) }}</td>
            <td class="right number" data-label="CGPA">{{ marks(student.cgpa) }}</td>
            <td class="right number" data-label="Applied">{{ student.application_count }}</td>
            <td class="plain" :class="{ nothing: state(student) === 'active' }">
              <span v-if="state(student) !== 'active'" class="tag" :class="student.is_active ? 'tag-deep' : 'tag-stop'">{{ statuses[state(student)] }}</span>
            </td>
            <td class="plain">
              <ActionButtons class="ends" :actions="studentActions(student)" :about="student.name" :disabled="busy" @act="run(student, $event)" />
            </td>
          </tr>
        </tbody>
      </table>
      <ListState v-else :has-answer="Boolean(answer)" :problem="problem" :title="isFiltered ? 'No student fits this search' : 'No student yet'" @retry="reload()">
        {{ isFiltered ? 'Try fewer letters, or show all of them.' : 'Students register themselves on the login page.' }}
        <template v-if="isFiltered" #action><button class="button" type="button" @click="clearFilters">Show all students</button></template>
      </ListState>
      <p v-if="more" class="show-more"><button class="button" type="button" @click="showMore">Show more ({{ more }} left)</button></p>
    </section>

    <AppDialog :open="Boolean(opened)" :title="opened?.name" side @close="open(null)">
      <div v-if="opened" class="stack">
        <dl class="facts">
          <dt>Roll number</dt>
          <dd>{{ opened.roll_no }}</dd>
          <dt>Email</dt>
          <dd><a :href="`mailto:${opened.email}`">{{ opened.email }}</a></dd>
          <dt>Phone</dt>
          <dd>{{ opened.phone || 'Not given' }}</dd>
          <dt>Skills</dt>
          <dd>{{ opened.skills || 'None given' }}</dd>
          <dt>Education</dt>
          <dd class="words">{{ opened.education || 'Not given' }}</dd>
          <dt>Resume</dt>
          <dd>
            <a v-if="opened.resume_filename" :href="`/api/resumes/${opened.id}`" target="_blank" rel="noopener">{{ opened.resume_filename }}</a>
            <template v-else>Not uploaded</template>
          </dd>
        </dl>
        <p><router-link :to="`/admin/applications?search=${encodeURIComponent(opened.roll_no)}`">Applications of this student</router-link></p>

        <form class="form correct" @submit.prevent="correct">
          <h3>Correct the marks</h3>
          <p class="hint">Students cannot change these themselves once they have applied.</p>
          <AlertBox :message="message" type="danger" />
          <label class="field">
            <span>Branch</span>
            <BranchSelect v-model="form.branch" required />
          </label>
          <label class="field half">
            <span>Year of study</span>
            <input v-model="form.year" type="number" min="1" max="6" inputmode="numeric" required />
          </label>
          <label class="field half">
            <span>CGPA</span>
            <input v-model="form.cgpa" type="number" step="0.01" min="0" max="10" inputmode="decimal" required />
          </label>
          <div><button class="button" :disabled="busy">Save the correction</button></div>
        </form>
      </div>
      <template v-if="opened" #footer>
        <ActionButtons :actions="studentActions(opened)" :disabled="busy" @act="run(opened, $event)" />
      </template>
    </AppDialog>
  </div>
</template>

<script>
import ActionButtons from '../components/ActionButtons.vue'
import AlertBox from '../components/AlertBox.vue'
import AppDialog from '../components/AppDialog.vue'
import BranchSelect from '../components/BranchSelect.vue'
import ListState from '../components/ListState.vue'
import ListTools from '../components/ListTools.vue'
import { apiFetch } from '../services/api'
import { matches, showMarks, yearName } from '../services/format'
import { longList } from '../services/list'
import { tell } from '../services/notes'
import { act, studentActions } from '../services/office'
import { filters, page } from '../services/page'

const state = (student) => (!student.is_active ? 'blacklisted' : student.is_placed ? 'placed' : 'active')

export default {
  name: 'AdminStudentsView',
  components: { ActionButtons, AlertBox, AppDialog, BranchSelect, ListState, ListTools },
  mixins: [page(() => '/admin/students'), filters(['search', 'status']), longList],
  data() {
    return {
      statuses: { active: 'Not placed yet', placed: 'Placed', blacklisted: 'Blacklisted' },
      form: {},
      message: '',
      busy: false,
    }
  },
  computed: {
    found() {
      return (this.answer || []).filter(
        (student) =>
          (!this.filters.status || state(student) === this.filters.status) &&
          matches(student, this.filters.search, ['name', 'roll_no', 'branch', 'email']),
      )
    },
  },
  watch: {
    'opened.id': {
      immediate: true,
      handler(id) {
        this.message = ''
        if (id) this.form = { branch: this.opened.branch, year: this.opened.year, cgpa: this.opened.cgpa }
      },
    },
  },
  methods: {
    state,
    studentActions,
    marks: showMarks,
    year: yearName,
    async run(student, action) {
      this.busy = true
      if (await act('students', student, action)) await this.reload(true)
      this.busy = false
    },
    async correct() {
      this.busy = true
      this.message = ''
      try {
        await apiFetch(`/admin/students/${this.opened.id}`, { method: 'PUT', body: this.form })
        tell(`The marks of ${this.opened.name} are corrected.`)
        await this.reload(true)
      } catch (error) {
        this.message = error.message
      } finally {
        this.busy = false
      }
    },
  },
}
</script>

<style scoped>
.correct {
  padding-top: 18px;
  border-top: 1px solid var(--line);
}

.correct .hint {
  margin-top: -12px;
}
</style>
