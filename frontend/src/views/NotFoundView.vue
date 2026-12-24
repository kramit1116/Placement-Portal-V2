<template>
  <div class="page">
    <h1>There is no page at this address</h1>
    <p class="muted">The link may be old, or a letter is missing.</p>
    <p><router-link class="button" to="/">Go to the start</router-link></p>
  </div>
</template>

<script>
export default {
  name: 'NotFoundView',
}
</script>

<style scoped>
p {
  margin-top: 12px;
}
</style>
