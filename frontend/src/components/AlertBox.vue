<template>
    <div v-if="message" v-bind:class="`alert alert-${type}`" role="alert">
        <p>{{ message }}</p>
    </div>
</template>

<script>
export default {
    name: "AlertBox",
    props: {
        message: {
            type: String,
            required: "",
        },
        type: {
            type: String,
            default: "info",
        },
    },
};
</script>