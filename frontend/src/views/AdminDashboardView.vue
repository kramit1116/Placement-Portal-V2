<template>
  <div>
    <div class="d-flex justify-content-between align-items-center mb-4">
        <h2 class="mb-0">Admin Dashboard</h2>
        <button class="btn btn-outline-primary" @click="loadDashboard">Refresh</button>
    </div>

    <AlertBox :message="message" :type="messageType" />

    <div class="row g-3">
        <div class="col-md-4" v-for="item in cards" :key="item.label">
            <div class="page-card text-center">
                <h3 class="text-primary">{{ item.value }}</h3>
                <p class="mb-0">{{ item.label }}</p>
            </div>
        </div>
    </div>
  </div>
</template>

<script>
import AlertBox from "../components/AlertBox.vue";
import { apiFetch } from "../services/api";

export default {
    name: "AdminDashboardView",
    components: { AlertBox},
    data() {
        return {
            stats : {},
            message: "",
            messageType: "info",
        };
    },
    computed: {
        cards() {
            return [
                {label: "Total Students", value: this.stats.total_students || 0},
                {label: "Total Companies", value: this.stats.total_companies || 0},
                {label: "Total Drives", value: this.stats.total_drives || 0},
                {label: "Applications", value: this.stats.total_applications || 0},
                {label: "Pending Companies", value: this.stats.pending_companies || 0},
                {label: "Pending Drives", value: this.stats.pending_drives || 0},
            ];
        },
    },
    methods: {
        async loadDashboard() {
            try {
                this.stats = await apiFetch("/admin/dashboard");
            } catch (error) {
                this.message = error.message;
                this.messageType = 'danger';
            }
        },
    },
    mounted() {
        this.loadDashboard();
    },
};
</script>