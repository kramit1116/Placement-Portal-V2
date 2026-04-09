<template>
    <div>
        <div class="d-flex justify-content-between align-items-center mb-3">
            <h2 class="mb-0">All Applications</h2>
            <button class="btn btn-outline-primary" @click="loadApplications">Refresh</button>

            <AlertBox :message="message" :type="messageType" />
        </div>

        <div class="page-card table-responsive">
            <table class="table align-middle">
                <thead>
                    <tr>
                        <th>Student Name</th>
                        <th>Roll No</th>
                        <th>Student Resume</th>
                        <th>Company Name</th>
                        <th>Job Title(drive)</th>
                        <th>Status</th>
                        <th>Interview</th>
                    </tr>
                </thead>
                <tbody>
                    <tr v-for="application in applications" :key="application.id">
                        <td>{{ application.student_name }}</td>
                        <td>{{ application.roll_no }}</td>
                        <td>
                            <a :href="getResumeUrl(application.resume_filename)" target="_blank"
                                class="btn btn-outline-info btn-sm">
                                View Resume
                            </a>
                        </td>
                        <td>{{ application.company_name }}</td>
                        <td>{{ application.job_title }}</td>
                        <td><span class="badge bg-secondary">{{ application.status }}</span></td>
                        <td>{{ application.interview_datetime || "-" }}</td>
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
    name: "AdminApplicationsView",
    components: { AlertBox },
    data() {
        return {
            applications: [],
            message: "",
            messageType: 'info',
        };
    },
    methods: {
        getResumeUrl(filename) {
            return `http://localhost:5000/api/student/resume/${filename}`;
        },
        async loadApplications() {
            try {
                this.applications = await apiFetch("/admin/applications");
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