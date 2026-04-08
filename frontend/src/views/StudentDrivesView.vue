<template>
    <div>
        <div class="d-flex justify-content-between align-items-center mb-3">
            <h2 class="mb-0">Browse Drives</h2>
            <button class="btn btn-outline-primary" @click="loadDrives">Search</button>
        </div>

        <AlertBox :message="message" :type="messageType" />

        <div class="page-card mb-4">
            <div class="row g-3">
                <div class="col-md-8">
                    <label for="search" class="form-label">Search</label>
                    <input type="text" class="form-control" id="search" v-model="search" placeholder="Company, title, description or skills" />
                </div>

                <div class="col-md-4 d-flex align-items-end">
                    <div class="form-check">
                        <input id="eligibleOnly" v-model="eligibleOnly" class="form-check-input" type="checkbox" />
                        <label for="eligibleOnly" class="form-check-label">Show only eligible drives</label>
                    </div>
                </div>
            </div>
        </div>
        
        <div class="row g-3">
            <div class="col-lg-6" v-for="drive in drives" :key="drive.id">
                <div class="page-card h-100">
                    <div class="d-flex justify-content-between align-items-start mb-2">
                        <div>
                            <h5 class="mb-1">{{ drive.job_title }}</h5>
                            <div class="small-text">{{ drive.company_name }}</div>
                        </div>
                        <span class="badge" :class="drive.eligible ? 'bg-success' : 'bg-warning text-dark'">
                            {{ drive.eligible ? "Eligible" : "Not Eligible" }}
                        </span>
                    </div>

                    <p class="small-text">{{ drive.job_description }}</p>
                    <p class="mb-1"><strong>Skills:</strong> {{ drive.required_skills || "N/A" }}</p>
                    <p class="mb-1"><strong>Salary:</strong> {{ drive.salary || "N/A" }}</p>
                    <p class="mb-1"><strong>Deadline:</strong> {{ new Date(drive.application_deadline).toLocaleString() }}</p>
                    <p class="mb-3"><strong>Eligibility Note:</strong> {{ drive.eligibility_message }}</p>

                    <button class="btn btn-primary" :disabled="!drive.eligible || drive.already_applied" @click="applyDrive(drive.id)">
                        {{ drive.already_applied ? "Already Applied" : "Apply" }}
                    </button>
                </div>
            </div>
        </div>
    </div>
</template>

<script>
import AlertBox from "../components/AlertBox.vue";
import { apiFetch } from "../services/api";

export default {
    name: 'StudentDrivesView',
    components: { AlertBox},
    data() {
        return {
            search: "",
            eligibleOnly: false,
            drives: [],
            message: "",
            messageType: "info",
        };
    },
    methods: {
        async loadDrives() {
            const params = new URLSearchParams();
            if (this.search) {
                params.append("search", this.search);
            }
            if (this.eligibleOnly) {
                params.append("eligible_only", "true");
            }

            try {
                this.drives = await apiFetch(`/student/drives?${params.toString()}`);
            } catch (error) {
                this.message = error.message;
                this.messageType = 'danger';
            }
        },
        async applyDrive(id) {
            try {
                const data = await apiFetch(`/student/drives/${id}/apply`, {
                    method: "POST",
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