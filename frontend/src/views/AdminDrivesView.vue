<template>
    <div>
        <div class="d-flex justify-content-between align-items-center mb-3">
            <h2 class="mb-0">Manage Drives</h2>
            <button class="btn btn-outline-primary" @click="loadDrives">Search</button>
        </div>

        <AlertBox :message="message" :type="messageType" />

        <div class="page-card mb-3">
            <div class="row g-3">
                <div class="col-md-6">
                    <label class="form-label">Search</label>
                    <input v-model="filters.search" class="form-control" placeholder="Job title or description" />
                </div>
                <div class="col-md-4">
                    <label class="form-label">Status</label>
                    <select v-model="filters.status" class="form-select">
                        <option value="">All</option>
                        <option value="pending">Pending</option>
                        <option value="approved">Approved</option>
                        <option value="rejected">Rejected</option>
                        <option value="closed">Closed</option>
                    </select>
                </div>
            </div>
        </div>

        <div class="page-card table-responsive">
            <table class="table align-middle">
                <thead>
                    <tr>
                        <th>Company</th>
                        <th>Job title</th>
                        <th>Status</th>
                        <th>Deadline</th>
                        <th>Applicants</th>
                        <th>Actions</th>
                    </tr>
                </thead>
                <tbody>
                    <tr v-for="drive in drives" :key="drive.id">
                        <td>{{ drive.company_name }}</td>
                        <td>{{ drive.job_title }}</td>
                        <td><span class="badge bg-secondary">{{ drive.status }}</span></td>
                        <td>{{ new Date(drive.application_deadline).toLocaleString() }}</td>
                        <td>{{ drive.applicant_count }}</td>
                        <td class="d-flex gap-2 flex-wrap">
                            <button class="btn btn-success btn-sm" @click="runAction(drive.id, 'approve')">Approve</button>
                            <button class="btn btn-warning btn-sm" @click="runAction(drive.id, 'reject')">Reject</button>
                            <button class="btn btn-outline-secondary btn-sm" @click="runAction(drive.id, 'close')">Close</button>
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

export default {
    name: "AdminDrivesView",
    components: { AlertBox },
    data() {
        return {
            filters: {
                search: "",
                status: "",
            },
            drives: [],
            message: "",
            messageType: "info",
        };
    },
    methods: {
        async loadDrives() {
            const params = new URLSearchParams();
            if (this.filters.search) {
                params.append("search", this.filters.search);
            }
            if (this.filters.status) {
                params.append("status", this.filters.status);
            }
            try {
                this.drives = await apiFetch(`/admin/drives?${params.toString()}`);
            } catch (error) {
                this.message = error.message;
                this.messageType = "danger";
            }
        },
        async runAction(id, action) {
            try {
                const data = await apiFetch(`/admin/drives/${id}/action`, {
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
    },
    mounted() {
        this.loadDrives();
    },
};
</script>