// A long list draws its first hundred rows, and the rest when somebody asks for them.
const STEP = 100

export const longList = {
  data() {
    return { limit: STEP }
  },
  computed: {
    rows() {
      return this.found.slice(0, this.limit)
    },
    more() {
      return Math.max(0, this.found.length - this.limit)
    },
    opened() {
      return (this.answer || []).find((item) => item.id === Number(this.$route.query.open)) || null
    },
  },
  methods: {
    showMore() {
      this.limit += STEP
    },
    open(item) {
      this.$router.replace({ query: { ...this.$route.query, open: item?.id } })
    },
  },
}
