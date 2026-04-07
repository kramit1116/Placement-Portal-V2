<template>
    <div v-if="message" v-bind:class="`alert alert-${type}`" role="alert">
        {{ message }}
    </div>
</template>

<script>
export default {
    name: "AlertBox",
    props: {
        message: {
            type: String,
            default: "",
        },
        type: {
            type: String,
            default: "info",
        },
    },
};
</script>