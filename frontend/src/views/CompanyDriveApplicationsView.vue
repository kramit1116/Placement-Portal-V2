<template>
    <div>
        <div class="d-flex justify-content-between align-items-center mb-3">
            <h2 class="mb-0">Drive Applications</h2>
            <button class="btn btn-outline-primary" @click="loadApplications">Refresh</button>
        </div>

        <AlertBox :message="message" :type="messageType" />

        <div class="page-card mb-4">
            <h5 class="mb-2">{{ drive.job_title || "Drive" }}</h5>
            <p class="small-text mb-0">
                {{ drive.company_name }} | {{ drive.status }} | Applicants: {{ applications.length }}
            </p>
        </div>

        <div class="page-card table-responsive mb-4">
            <table class="table align-middle">
                <thead>
                    <tr>
                        <th>Student name</th>
                        <th>Branch</th>
                        <th>Status</th>
                        <th>Interview</th>
                        <th>Edit</th>
                        <th>Resume</th>
                    </tr>
                </thead>
                <tbody>
                    <tr v-for="item in applications" :key="item.id">
                        <td>{{ item.student_name }}</td>
                        <td>{{ item.student_branch }}</td>
                        <td>{{ item.status }}</td>
                        <td>{{ formatDate(item.interview_datetime) }}</td>
                        <td>
                            <button class="btn btn-outline-primary btn-sm"
                                @click="selectApplication(item)">Edit</button>
                        </td>
                        <td>
                            <a v-if="item.resume_filename" :href="getResumeUrl(item.resume_filename)" target="_blank"
                                class="btn btn-outline-secondary btn-sm">
                                View Resume
                            </a>
                            <span v-else class="text-muted">No Resume</span>
                        </td>
                    </tr>
                </tbody>
            </table>
        </div>

        <div class="page-card" v-if="selected.id">
            <h5 class="mb-3">Update Application</h5>
            <form @submit.prevent="saveApplication" class="row g-3">
                <div class="col-md-6">
                    <label for="st_name" class="form-label">Student Name</label>
                    <input type="text" class="form-control" id="st_name" :value="selected.student_name" disabled />
                </div>
                <div class="col-md-6">
                    <label class="form-label">Status</label>
                    <select v-model="form.status" class="form-select">
                        <option value="applied">Applied</option>
                        <option value="shortlisted">Shortlisted</option>
                        <option value="interview_scheduled">Interview Scheduled</option>
                        <option value="selected">Selected</option>
                        <option value="rejected">Rejected</option>
                        <option value="placed">Placed</option>
                    </select>
                </div>
                <div class="col-md-6">
                    <label class="form-label">Interview Date Time</label>
                    <input v-model="form.interview_datetime" type="datetime-local" class="form-control" />
                </div>
                <div class="col-md-6">
                    <label class="form-label">Position(job) Title</label>
                    <input v-model="form.job_title" class="form-control" />
                </div>
                <div class="col-md-6">
                    <label class="form-label">Salary Package</label>
                    <input v-model="form.salary" class="form-control" />
                </div>
                <div class="col-md-6">
                    <label class="form-label">Joining Date</label>
                    <input v-model="form.joining_date" type="date" class="form-control" />
                </div>
                <div class="col-12">
                    <label class="form-label">Feedback</label>
                    <textarea v-model="form.feedback" class="form-control" rows="2"></textarea>
                </div>
                <div class="col-12">
                    <button class="btn btn-primary">Save Application</button>
                </div>
            </form>
        </div>
    </div>
</template>

<script>
import AlertBox from "../components/AlertBox.vue";
import { apiFetch } from "../services/api";

export default {
    name: "CompanyDriveApplicationsView",
    components: { AlertBox },
    data() {
        return {
            drive: {},
            applications: [],
            selected: {},
            form: {
                status: "applied",
                interview_datetime: "",
                job_title: "",
                salary: "",
                joining_date: "",
                feedback: "",
            },
            message: "",
            messageType: "info",
        };
    },
    methods: {
        getResumeUrl(filename) {
            return `http://localhost:5000/api/student/resume/${filename}`;
        },
        formatDate(value) {
            return value ? new Date(value).toLocaleString() : "-";
        },
        formatDateInput(value) {
            if (!value) {
                return "";
            }
            const date = new Date(value);
            const year = date.getFullYear();
            const month = String(date.getMonth() + 1).padStart(2, "0");
            const day = String(date.getDate()).padStart(2, "0");
            const hours = String(date.getHours()).padStart(2, "0");
            const minutes = String(date.getMinutes()).padStart(2, "0");
            return `${year}-${month}-${day}T${hours}:${minutes}`;
        },
        selectApplication(item) {
            this.selected = item;
            this.form.status = item.status;
            this.form.interview_datetime = this.formatDateInput(item.interview_datetime);
            this.form.job_title = item.job_title || "";
            this.form.salary = "";
            this.form.joining_date = "";
            this.form.feedback = item.feedback || "";
        },
        async loadApplications() {
            try {
                const data = await apiFetch(`/company/drives/${this.$route.params.id}/applications`);
                this.drive = data.drive;
                this.applications = data.applications;
            } catch (error) {
                this.message = error.message;
                this.messageType = "danger";
            }
        },
        async saveApplication() {
            try {
                const payload = { ...this.form };
                if (payload.interview_datetime) {
                    payload.interview_datetime = new Date(payload.interview_datetime).toISOString();
                }
                if (payload.joining_date) {
                    payload.joining_date = new Date(payload.joining_date).toISOString();
                }
                const data = await apiFetch(`/company/applications/${this.selected.id}`, {
                    method: "PUT",
                    body: payload,
                });
                this.message = data.message;
                this.messageType = "success";
                this.loadApplications();
            } catch (error) {
                this.message = error.message;
                this.messageType = "danger";
            }
        },
    },
    mounted() {
        this.loadApplications();
    }
};
</script>