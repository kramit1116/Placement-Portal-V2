<template>
    <div>
        <div class="d-flex justify-content-between align-items-center mb-3">
            <h2 class="mb-0">Manage Companies</h2>
            <button class="btn btn-outline-primary" @click="loadCompanies">Search</button>
        </div>

        <AlertBox :message="message" :type="messageType" /> 

        <div class="page-card mb-3">
            <div class="row g-3">
                <div class="col-md-6">
                    <label for="search" class="form-label">Search</label>
                    <input type="text" class="form-control" id="search" v-model="filters.search" placeholder="Company name or industry" />
                </div>
                <div class="col-md-4">
                    <label for="status" class="form-label">Status</label>
                    <select v-model="filters.status" class="form-select">
                        <option value="">All</option>
                        <option value="pending">Pending</option>
                        <option value="approved">Approved</option>
                        <option value="rejected">Rejected</option>
                    </select>
                </div>
            </div>
        </div>

        <div class="page-card table-responsive">
            <table class="table algin-middle">
                <thead>
                    <tr>
                        <th>Company Name</th>
                        <th>Industry</th>
                        <th>Status</th>
                        <th>Flags</th>
                        <th>Actions</th>
                    </tr>
                </thead>
                <tbody>
                    <tr v-for="comapny in companies" :key="comapny.id">
                        <td>{{ comapny.name }}</td>
                        <td>{{ comapny.industry || "N/A" }}</td>
                        <td><span class="badge bg-secondary">{{ comapny.approval_status }}</span></td>
                        <td>
                            <span v-if="comapny.is_active" class="badge bg-success">Active</span>
                            <span v-else class="badge bg-danger">Inactive</span>
                        </td>
                        <td class="d-flex gap-2 flex-wrap">
                            <button class="btn btn-success btn-sm" @click="runAction(comapny.id, 'approve')">Approve</button>
                            <button class="btn btn-warning btn-sm" @click="runAction(comapny.id, 'reject')">Reject</button>
                            <button class="btn btn-outline-danger btn-sm" @click="runAction(comapny.id, 'blacklist')">Blacklist</button>
                            <button class="btn btn-outline-secondary btn-sm" @click="runAction(comapny.id, 'unblacklist')">Unblacklist</button>
                        </td>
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
    name: "AdminCompaniesView",
    components: { AlertBox},
    data() {
        return {
            filters: {
                search: "",
                status: "",
            },
            companies: [],
            message: "",
            messageType: "info",
        };
    },
    methods: {
        async loadCompanies() {
            const params = new URLSearchParams();
            if (this.filters.search) {
                params.append("search", this.filters.search);
            }
            if (this.filters.status) {
                params.append('status', this.filters.status);
            }

            try {
                this.companies = await apiFetch(`/admin/companies?${params.toString()}`);             
            } catch (error) {
                this.message = error.message;
                this.messageType = "danger";
            }
        },
        async runAction(id, action) {
            try {
                const data = await apiFetch(`/admin/companies/${id}/action`, {
                    method: "POST",
                    body: {action},
                });
                this.message = data.message;
                this.messageType = "success";
                this.loadCompanies();
            } catch (error) {
                this.message = error.message;
                this.messageType = "danger";

            }
        },
    },
    mounted() {
        this.loadCompanies();
    },
};
</script>