<template>
  <!-- The part of the form that registering and the profile share. -->
  <label class="field half">
    <span>Industry</span>
    <input v-model.trim="form.industry" maxlength="100" placeholder="Software" />
  </label>
  <label class="field half">
    <span>Location</span>
    <input v-model.trim="form.location" maxlength="100" placeholder="Bengaluru" />
  </label>
  <label class="field half">
    <span>HR phone number</span>
    <input v-model.trim="form.hr_contact" type="tel" maxlength="15" />
  </label>
  <label class="field half">
    <span>Website</span>
    <input v-model.trim="form.website" inputmode="url" maxlength="190" placeholder="https://" />
  </label>
  <label class="field">
    <span>About the company</span>
    <textarea v-model.trim="form.description" maxlength="2000" rows="4"></textarea>
    <small>Students read this next to every drive.</small>
  </label>
</template>

<script>
export default {
  name: 'CompanyFields',
  props: {
    // A reactive object of the parent. The fields write into it, like the fields of any form.
    value: { type: Object, required: true },
  },
  computed: {
    form() {
      return this.value
    },
  },
}
</script>
