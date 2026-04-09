<template>
    <div>
        <div class="d-flex justify-content-between align-items-center mb-3">
            <h2 class="mb-0">Placement History</h2>
            <button class="btn btn-outline-primary" @click="loadPlacements">Refresh</button>
        </div>

        <AlertBox :message="message" :type="messageType" />

        <div class="page-card table-responsive">
            <table class="table align-middle">
                <thead>
                    <tr>
                        <th>Company</th>
                        <th>Position</th>
                        <th>Salary</th>
                        <th>Joining Date</th>
                        <th>Confirmation</th>
                    </tr>
                </thead>
                <tbody>
                    <tr v-for="item in placements" :key="item.id">
                        <td>{{ item.company_name }}</td>
                        <td>{{ item.job_title }}</td>
                        <td>{{ item.salary || "-" }}</td>
                        <td>{{ item.joining_date || "-" }}</td>
                        <td>
                            <button class="btn btn-outline-success btn-sm"
                                @click="downloadConfirmation(item)">Download</button>
                        </td>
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
    name: "StudentPlacementsView",
    components: { AlertBox },
    data() {
        return {
            placements: [],
            message: "",
            messageType: "info",
        };
    },
    methods: {
        async loadPlacements() {
            try {
                this.placements = await apiFetch("/student/placements");
            } catch (error) {
                this.message = error.message;
                this.messageType = "danger";
            }
        },
        async downloadConfirmation(item) {
            try {
                await downloadWithToken(`/student/placements/${item.id}/confirmation`,
                    `placement_confirmation_${item.id}.html`
                );
            } catch (error) {
                this.message = error.message;
                this.messageType = "danger";
            }
        },
    },
    mounted() {
        this.loadPlacements();
    },
};
</script>