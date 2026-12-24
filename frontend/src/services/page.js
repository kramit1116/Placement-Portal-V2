import { load, loadAgain, remembered, showing } from './api'

const CHECK_AFTER = 30 * 1000

// A page that shows one answer of the API. It shows the last one it knows at once, asks for a new one, and asks again
// when somebody comes back to it.
export function page(pathOf) {
  return {
    data() {
      return { problem: '', loading: false, loadedAt: 0 }
    },
    computed: {
      path() {
        return pathOf(this)
      },
      answer() {
        return remembered(this.path)
      },
    },
    watch: {
      path() {
        this.reload()
      },
    },
    methods: {
      async reload(changed = false) {
        const path = this.path
        showing(path)
        this.loading = true
        try {
          await (changed ? loadAgain(path) : load(path))
          this.problem = ''
          this.loadedAt = Date.now()
        } catch (error) {
          if (path === this.path) this.problem = error.message
        } finally {
          this.loading = false
        }
      },
      reloadIfOld() {
        if (!document.hidden && Date.now() - this.loadedAt > CHECK_AFTER) this.reload()
      },
    },
    mounted() {
      this.reload()
      document.addEventListener('visibilitychange', this.reloadIfOld)
      window.addEventListener('online', this.reloadIfOld)
      this.checkTimer = setInterval(this.reloadIfOld, 60 * 1000)
    },
    beforeUnmount() {
      document.removeEventListener('visibilitychange', this.reloadIfOld)
      window.removeEventListener('online', this.reloadIfOld)
      clearInterval(this.checkTimer)
    },
  }
}

// Search text and filters live in the address, so that a reload or a shared link shows the same list.
export function filters(names) {
  return {
    data() {
      return { filters: Object.fromEntries(names.map((name) => [name, String(this.$route.query[name] || '')])) }
    },
    watch: {
      filters: {
        deep: true,
        handler(values) {
          const query = { ...this.$route.query }
          for (const name of names) {
            if (values[name]) query[name] = values[name]
            else delete query[name]
          }
          this.$router.replace({ query })
        },
      },
    },
    computed: {
      isFiltered() {
        return names.some((name) => this.filters[name])
      },
    },
    methods: {
      clearFilters() {
        for (const name of names) this.filters[name] = ''
      },
    },
  }
}
