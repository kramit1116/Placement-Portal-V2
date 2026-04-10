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
        </div>

        <div class="page-card mb-4">
            <div class="d-flex justify-content-between align-items-center mb-3">
                <h5 class="mb-0">Export Application History</h5>
                <button class="btn btn-primary" @click="startExport">Export CSV</button>
            </div>
            <p class="small-text mb-2">Trigger the async CSV job from here.</p>
            <div v-if="exportState" class="small-text">Status: {{ exportState }}</div>
            <button v-if="exportFilename" class="btn btn-outline-success btn-sm mt-2" @click="downloadExport">
                Download CSV
            </button>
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
</template>

<script>
import AlertBox from "../components/AlertBox.vue";
import { apiFetch, downloadWithToken } from "../services/api";

export default {
    name: "StudentDashboardView",
    components: { AlertBox },
    data() {
        return {
            dashboard: {},
            message: "",
            messageType: "info",
            exportState: "",
            exportFilename: "",
            exportTimer: null,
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
        async startExport() {
            this.exportState = "starting";
            this.exportFilename = "";
            try {
                const data = await apiFetch("/student/export/applications", {
                    method: "POST",
                });
                if (data.mode === "sync") {
                    this.exportState = "done";
                    this.exportFilename = data.filename;
                    return;
                }
                this.exportState = "pending";
                this.pollExport(data.task_id);
            } catch (error) {
                this.message = error.message;
                this.messageType = "danger";
            }
        },
        pollExport(taskId) {
            if (this.exportTimer) {
                clearInterval(this.exportTimer);
            }

            this.exportTimer = setInterval(async () => {
                try {
                    const data = await apiFetch(`/student/export/${taskId}`);
                    this.exportState = data.status;
                    if (data.status === "done") {
                        this.exportFilename = data.filename;
                        clearInterval(this.exportTimer);
                    }
                    if (data.status === "failed") {
                        clearInterval(this.exportTimer);
                    }
                } catch (error) {
                    this.message = error.message;
                    this.messageType = "danger";
                    clearInterval(this.exportTimer);
                }
            }, 2500);
        },
        async downloadExport() {
            try {
                await downloadWithToken(
                    `/student/export/download/${this.exportFilename}`,
                    this.exportFilename
                );
            } catch (error) {
                this.message = error.message;
                this.messageType = "danger";
            }
        },
    },
    mounted() {
        this.loadDashboard();
    },
    beforeUnmount() {
        if (this.exportTimer) {
            clearInterval(this.exportTimer);
        }
    },
};
</script>