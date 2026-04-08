<template>
    <div>
        <div class="d-flex justify-content-between align-items-center mb-4">
            <h2 class="mb-0">Student Dashboard</h2>
            <button class="btn btn-outline-primary" @click="loadDashboard">Refresh</button>
        </div>

        <AlertBox :message="message" :type="messageType" />

        <div class="row g-3 mb-4">
            <div class="col-md-3">
                <div class="page-card text-center">
                    <h3 class="text-primary">{{ dashboard.stats?.applications || 0 }}</h3>
                    <p class="mb-0">Applications</p>
                </div>
            </div>
            <div class="col-md-3">
                <div class="page-card text-center">
                    <h3 class="text-primary">{{ dashboard.stats?.shortlisted || 0 }}</h3>
                    <p class="mb-0">Shortlisted</p>
                </div>
            </div>
            <div class="col-md-3">
                <div class="page-card text-center">
                    <h3 class="text-primary">{{ dashboard.stats?.selected || 0 }}</h3>
                    <p class="mb-0">Selected</p>
                </div>
            </div>
            <div class="col-md-3">
                <div class="page-card text-center">
                    <h3 class="text-primary">{{ dashboard.stats?.placements || 0 }}</h3>
                    <p class="mb-0">Placements</p>
                </div>
            </div>

            <div class="page-card mb-4">
                <h5 class="mb-3">Recent Applications</h5>
                <table class="table">
                    <thead>
                        <tr>
                            <th>Company</th>
                            <th>Drive(Job Role)</th>
                            <th>Status</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr v-for="app in dashboard.applications || []" :key="app.id">
                            <td>{{ app.company_name }}</td>
                            <td>{{ app.job_title }}</td>
                            <td>{{ app.status }}</td>
                        </tr>
                    </tbody>
                </table>
            </div>

            <div class="page-card">
                <h5 class="mb-3">Placement History</h5>
                <table class="table">
                    <thead>
                        <tr>
                            <th>Company</th>
                            <th>Position</th>
                            <th>Salary</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr v-for="item in dashboard.placements || []" :key="item.id">
                            <td>{{ item.company_name }}</td>
                            <td>{{ item.job_title }}</td>
                            <td>{{ item.salary }}</td>
                        </tr>
                    </tbody>
                </table>
            </div>
        </div>
    </div>
</template>

<script>
import AlertBox from "../components/AlertBox.vue";
import { apiFetch } from "../services/api";

export default {
    name: "StudentDashboardView",
    components: { AlertBox },
    data() {
        return {
            dashboard: {},
            message: "",
            messageType: "info",
        };
    },
    methods: {
        async loadDashboard() {
            try {
                this.dashboard = await apiFetch("/student/dashboard");
            } catch (error) {
                this.message = error.message;
                this.messageType = "danger";
            }
        },
    },
    mounted() {
        this.loadDashboard();
    },
};
</script>