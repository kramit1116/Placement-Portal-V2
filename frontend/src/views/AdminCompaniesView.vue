<template>
  <div class="page">
    <div class="page-head">
      <div>
        <h1>Companies</h1>
        <p>A company can log in and post drives once you have approved it.</p>
      </div>
    </div>

    <ListTools v-model:search="filters.search" v-model:status="filters.status" hint="Name, industry, city or email" all="All companies"
      :options="statuses" :result="answer ? `${found.length} of ${answer.length}` : ''" />

    <section class="sheet">
      <table v-if="rows.length" class="rows">
        <thead>
          <tr>
            <th>Company</th>
            <th>Industry</th>
            <th>City</th>
            <th>Status</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="company in rows" :key="company.id">
            <td class="main"><button type="button" class="link-button" @click="open(company)">{{ company.name }}</button></td>
            <td data-label="Industry" :class="{ nothing: !company.industry }">{{ company.industry }}</td>
            <td data-label="City" :class="{ nothing: !company.location }">{{ company.location }}</td>
            <td class="plain"><span class="tag" :class="look(company)">{{ statuses[state(company)] }}</span></td>
            <td class="plain">
              <ActionButtons class="ends" :actions="companyActions(company)" :about="company.name" :disabled="busy" @act="run(company, $event)" />
            </td>
          </tr>
        </tbody>
      </table>
      <ListState v-else :has-answer="Boolean(answer)" :problem="problem" :title="isFiltered ? 'No company fits this search' : 'No company yet'" @retry="reload()">
        {{ isFiltered ? 'Try fewer letters, or show all of them.' : 'Companies register themselves on the login page.' }}
        <template v-if="isFiltered" #action><button class="button" type="button" @click="clearFilters">Show all companies</button></template>
      </ListState>
      <p v-if="more" class="show-more"><button class="button" type="button" @click="showMore">Show more ({{ more }} left)</button></p>
    </section>

    <AppDialog :open="Boolean(opened)" :title="opened?.name" side @close="open(null)">
      <div v-if="opened" class="stack">
        <p><span class="tag" :class="look(opened)">{{ statuses[state(opened)] }}</span></p>
        <p class="words">{{ opened.description || 'The company has not written anything about itself yet.' }}</p>
        <dl class="facts">
          <dt>Industry</dt>
          <dd>{{ opened.industry || 'Not given' }}</dd>
          <dt>City</dt>
          <dd>{{ opened.location || 'Not given' }}</dd>
          <dt>Email</dt>
          <dd><a :href="`mailto:${opened.email}`">{{ opened.email }}</a></dd>
          <dt>Phone</dt>
          <dd>{{ opened.hr_contact || 'Not given' }}</dd>
          <dt>Website</dt>
          <dd>
            <a v-if="opened.website" :href="opened.website" target="_blank" rel="noopener noreferrer">{{ opened.website }}</a>
            <template v-else>Not given</template>
          </dd>
        </dl>
        <p><router-link :to="`/admin/drives?search=${encodeURIComponent(opened.name)}`">Drives of this company</router-link></p>
      </div>
      <template v-if="opened" #footer>
        <ActionButtons :actions="companyActions(opened)" :disabled="busy" @act="run(opened, $event)" />
      </template>
    </AppDialog>
  </div>
</template>

<script>
import ActionButtons from '../components/ActionButtons.vue'
import AppDialog from '../components/AppDialog.vue'
import ListState from '../components/ListState.vue'
import ListTools from '../components/ListTools.vue'
import { matches } from '../services/format'
import { longList } from '../services/list'
import { act, companyActions } from '../services/office'
import { filters, page } from '../services/page'

const state = (company) => (company.is_active ? company.approval_status : 'blacklisted')

export default {
  name: 'AdminCompaniesView',
  components: { ActionButtons, AppDialog, ListState, ListTools },
  mixins: [page(() => '/admin/companies'), filters(['search', 'status']), longList],
  data() {
    return {
      statuses: { pending: 'Waiting', approved: 'Approved', rejected: 'Rejected', blacklisted: 'Blacklisted' },
      busy: false,
    }
  },
  computed: {
    found() {
      return (this.answer || []).filter(
        (company) =>
          (!this.filters.status || state(company) === this.filters.status) &&
          matches(company, this.filters.search, ['name', 'industry', 'location', 'email']),
      )
    },
  },
  methods: {
    state,
    companyActions,
    look: (company) => ({ pending: 'tag-soon', approved: 'tag-good' })[state(company)] || 'tag-stop',
    async run(company, action) {
      this.busy = true
      if (await act('companies', company, action)) await this.reload(true)
      this.busy = false
    },
  },
}
</script>
