<template>
  <svg :width="size" :height="size" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.7"
    stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
    <path v-for="path in paths" :key="path" :d="path" />
  </svg>
</template>

<script>
const PATHS = {
  today: ['M3.5 4.5h13v12h-13z', 'M3.5 8.2h13', 'M7 2.8v3', 'M13 2.8v3', 'M7.2 12.2l1.9 1.9 3.6-3.7'],
  drives: ['M3 6.8h14v9.4H3z', 'M7.3 6.8V4.2h5.4v2.6', 'M3 11h14', 'M10 10v2'],
  list: ['M4 5h.01', 'M4 10h.01', 'M4 15h.01', 'M7.5 5H17', 'M7.5 10H17', 'M7.5 15H17'],
  person: ['M10 9.6a3.3 3.3 0 100-6.6 3.3 3.3 0 000 6.6z', 'M3.6 17c.6-3.2 3-5 6.4-5s5.800 1.800 6.400 5'],
  people: ['M7.500 9.500a2.900 2.900 0 100-5.800 2.900 2.900 0 000 5.800z', 'M2 16.500c.500-2.900 2.500-4.500 5.500-4.500s5 1.600 5.500 4.500', 'M13 4a2.900 2.900 0 010 5.300', 'M15.300 12.600c1.500.700 2.400 2 2.700 3.900'],
  company: ['M4 17V3.500h8V17', 'M12 8h4v9', 'M2.500 17h15', 'M6.700 6.800h2.600', 'M6.700 10h2.600', 'M6.700 13.200h2.600'],
  placed: ['M10 12.200a4.600 4.600 0 100-9.200 4.600 4.600 0 000 9.200z', 'M7.200 11.500L6 17l4-2 4 2-1.200-5.500'],
  mail: ['M2.800 4.800h14.400v10.400H2.800z', 'M3.200 5.300L10 11l6.800-5.700'],
  search: ['M8.800 14.600a5.800 5.800 0 100-11.600 5.800 5.800 0 000 11.600z', 'M13.200 13.200L17 17'],
  clock: ['M10 17a7 7 0 100-14 7 7 0 000 14z', 'M10 6v4.300l2.800 1.700'],
  file: ['M5 2.800h6.500L15.500 7v10.200H5z', 'M11.300 3v4.200h4', 'M7.700 10.700h5', 'M7.700 13.700h5'],
  download: ['M10 3v9.500', 'M6.200 9l3.800 3.700L13.800 9', 'M3.500 16.500h13'],
  refresh: ['M16.500 8A6.800 6.800 0 004 7', 'M3.500 3.500V7.200h3.700', 'M3.500 12A6.800 6.800 0 0016 13', 'M16.500 16.500v-3.700h-3.700'],
  plus: ['M10 4v12', 'M4 10h12'],
  close: ['M5 5l10 10', 'M15 5L5 15'],
  back: ['M12 4.500L6.500 10l5.500 5.500'],
  next: ['M8 4.500l5.500 5.500L8 15.500'],
  check: ['M4 10.500l4 4L16.500 6'],
  lock: ['M5 9h10v7.500H5z', 'M7 9V6.500a3 3 0 016 0V9'],
}

export default {
  name: 'AppIcon',
  props: {
    name: { type: String, required: true },
    size: { type: Number, default: 20 },
  },
  computed: {
    paths() {
      return PATHS[this.name] || []
    },
  },
}
</script>

<style scoped>
svg {
  flex: none;
}
</style>
