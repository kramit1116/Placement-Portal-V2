<template>
    <div>
        <div class="d-flex justify-content-between align-items-center mb-4">
            <h2 class="mb-0">Company Dashboard</h2>
        </div>

        <AlertBox :message="message" :type="messageType" />

        <div class="row g-3 mb-3">
            <div class="col-md-4">
                <div class="page-card text-center">
                    <h3 class="text-primary">{{ dashboard.stats?.total_drives || 0 }}</h3>
                    <p class="mb-0">Total Drives</p>
                </div>
            </div>
            <div class="col-md-4">
                <div class="page-card text-center">
                    <h3 class="text-primary">{{ dashboard.stats?.total_placed || 0 }}</h3>
                    <p class="mb-0">Total Placed</p>
                </div>
            </div>
            <div class="col-md-4">
                <div class="page-card text-center">
                    <h3 class="text-primary">{{ dashboard.stats?.total_applications || 0 }}</h3>
                    <p class="mb-0">Total Applications</p>
                </div>
            </div>

            <div class="page-card">
                <h5 class="mb-3">Recent Drives</h5>
                <table class="table">
                    <thead>
                        <tr>
                            <th>Title</th>
                            <th>Status</th>
                            <th>Applicants</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr v-for="drive in dashboard.drives || []" :key="drive.id">
                            <td>{{ drive.job_title }}</td>
                            <td>{{ drive.status }}</td>
                            <td>{{ drive.applicant_count }}</td>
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
    name: "CompanyDashboardView",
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
                this.dashboard = await apiFetch("/company/dashboard");
            } catch (error) {
                this.message = error.message;
                this.messageType = "danger";
            }
        }
    },
    mounted() {
        this.loadDashboard();
}};
</script>