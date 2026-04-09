<template>
    <div>
        <div class="d-flex justify-content-between align-items-center mb-3">
            <h2 class="mb-0">My Applications</h2>
            <button class="btn btn-outline-primary" @click="loadApplications">Refresh</button>
        </div>

        <AlertBox :message="message" :type="messageType" />

        <div class="page-card table-responsive">
            <table class="table align-middle">
                <thead>
                    <tr>
                        <th>Company</th>
                        <th>Job Title</th>
                        <th>Status</th>
                        <th>Applied On</th>
                        <th>Interview</th>
                        <th>Feedback</th>
                    </tr>
                </thead>
                <tbody>
                    <tr v-for="item in applications" :key="item.id">
                        <td>{{ item.company_name }}</td>
                        <td>{{ item.job_title }}</td>
                        <td><span class="badge bg-secondary">{{ item.status }}</span></td>
                        <td>{{ formatDate(item.applied_at) }}</td>
                        <td>{{ formatDate(item.interview_datetime) }}</td>
                        <td>{{ item.feedback || "-" }}</td> 
                    </tr>
                </tbody>
            </table>
        </div>
    </div>
</template>

<script>
import AlertBox from "../components/AlertBox.vue";
import { apiFetch } from "../services/api";

export default {
    name: "StudentApplicationsView",
    components: { AlertBox },
    data() {
        return {
            applications: [],
            message: "",
            messageType: 'info',
        };
    },
    methods: {
        formatDate(value) {
            return value ? new Date(value).toLocaleString() : "-";
        },
        async loadApplications() {
            try {
                this.applications = await apiFetch("/student/applications");
            } catch (error) {
                this.message = error.message;
                this.messageType = "danger";
            }
        },
    },
    mounted() {
        this.loadApplications();
    },
};
</script>