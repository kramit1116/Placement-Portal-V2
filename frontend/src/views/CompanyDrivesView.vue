<template>
    <div>
        <h2 class="mb-3">Company Drives</h2>
        <AlertBox :message="message" :type="messageType" />

        <div class="page-card mb-4">
            <h5 class="mb-3">Create New Drive</h5>
            <form @submit.prevent="createDrive" class="row g-3">
                <div class="col-md-6">
                    <label for="job_title" class="form-label">Job Title *</label>
                    <input type="text" class="form-control" id="job_title" v-model="form.job_title" required />
                </div>
                <div class="col-md-6">
                    <label for="application_deadline" class="form-label">Application Deadline *</label>
                    <input type="datetime-local" class="form-control" id="application_deadline"
                        v-model="form.application_deadline" required />
                </div>
                <div class="col-md-6">
                    <label for="salary" class="form-label">Salary (INR)</label>
                    <input type="text" class="form-control" id="salary" v-model="form.salary" />
                </div>
                <div class="col-12">
                    <label for="description" class="form-label">Job Description *</label>
                    <textarea class="form-control" id="description" v-model="form.job_description" rows="2"
                        required></textarea>
                </div>
                <div class="col-md-6">
                    <label for="eligible" class="form-label">Eligible Branches</label>
                    <input type="text" class="form-control" id="eligible" v-model="form.eligible_branches" />
                </div>
                <div class="col-md-3">
                    <label for="cgpa" class="form-label">Minimum CGPA</label>
                    <input type="number" step="0.01" min="0" max="10" class="form-control" id="cgpa"
                        v-model="form.min_cgpa" />
                </div>
                <div class="col-md-3">
                    <label for="eligible_year" class="form-label">Eligible Year</label>
                    <input type="number" class="form-control" id="eligible_year" v-model="form.eligible_year" />
                </div>
                <div class="col-12">
                    <label for="required_skills" class="form-label">Required Skills</label>
                    <textarea class="form-control" id="required_skills" v-model="form.required_skills"
                        rows="2"></textarea>
                </div>
                <div class="col-12">
                    <button class="btn btn-primary">Create Drive</button>
                </div>
            </form>
        </div>

        <div class="page-card table-responsive">
            <table class="table align-middle">
                <thead>
                    <tr>
                        <th>Job Title</th>
                        <th>Status</th>
                        <th>Deadline</th>
                        <th>Applicants</th>
                        <th>Status</th>
                        <th>Manage</th>
                        <th>Actions</th>
                    </tr>
                </thead>
                <tbody>
                    <tr v-for="drive in drives" :key="drive.id">
                        <td>{{ drive.job_title }}</td>
                        <td>{{ drive.status }}</td>
                        <td>{{ formatDate(drive.application_deadline) }}</td>
                        <td>{{ drive.applicant_count }}</td>
                        <td>{{ drive.status }}</td>
                        <td>
                            <router-link class="btn btn-outline-primary btn-sm"
                                :to="`/company/drives/${drive.id}/applications`">
                                Applicants
                            </router-link>
                        </td>
                        <td>
                            <button class="btn btn-sm btn-warning me-2" @click="driveAction(drive.id, 'close')">
                                Close
                            </button>

                            <button class="btn btn-sm btn-danger" @click="driveAction(drive.id, 'remove')">
                                Remove
                            </button>

                        </td>
                    </tr>
                </tbody>
            </table>
        </div>
    </div>
</template>

<script>
import AlertBox from "../components/AlertBox.vue"
import { apiFetch } from "../services/api";

function defaultForm() {
    return {
        job_title: "",
        job_description: "",
        salary: "",
        application_deadline: "",
        eligible_branches: "all",
        min_cgpa: 0,
        eligible_year: 0,
        required_skills: "",
    };
}

export default {
    name: "CompanyDrivesView",
    components: { AlertBox },
    data() {
        return {
            form: defaultForm(),
            drives: [],
            message: "",
            messageType: "info",
        };
    },
    methods: {
        async driveAction(id, action) {
            if (!confirm("Are you sure?")) {
                return;
            }

            try {
                const data = await apiFetch(`/company/drives/${id}/action`, {
                    method: "POST",
                    body: { action },
                });
                this.message = data.message;
                this.messageType = "success";
                this.loadDrives();
            } catch (error) {
                this.message = error.message;
                this.messageType = "danger";
            }
        },
        formatDate(value) {
            return value ? new Date(value).toLocaleString() : "N/A";
        },
        async loadDrives() {
            try {
                this.drives = await apiFetch("/company/drives");
            } catch (error) {
                this.message = error.message;
                this.messageType = "danger";
            }
        },
        async createDrive() {
            try {
                const payload = { ...this.form };
                payload.application_deadline = new Date(this.form.application_deadline).toISOString();
                const data = await apiFetch("/company/drives", {
                    method: "POST",
                    body: payload,
                });
                this.message = data.message;
                this.messageType = "success";
                this.form = defaultForm();
                this.loadDrives();
            } catch (error) {
                this.message = error.message;
                this.messageType = "danger";
            }
        },
    },
    mounted() {
        this.loadDrives();
    },
};
</script>