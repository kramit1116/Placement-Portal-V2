<template>
    <div class="row">
        <div class="col-lg-8">
            <h2 class="mb-3">Company Profile</h2>
            <AlertBox :message="message" :type="messageType" />

            <form @submit.prevent="saveProfile" class="row g-3">
                <div class="col-md-6">
                    <label for="name" class="form-label">Company Name</label>
                    <input type="text" class="form-control" id="name" v-model="form.name" />
                </div>
                <div class="col-md-6">
                    <label for="industry" class="form-label">Industry</label>
                    <input type="text" class="form-control" id="industry" v-model="form.industry" />
                </div>
                <div class="col-md-6">
                    <label for="location" class="form-label">Location</label>
                    <input type="text" class="form-control" id="location" v-model="form.location" />
                </div>
                <div class="col-md-6">
                    <label for="hr_contact" class="form-label">HR Contact</label>
                    <input type="text" class="form-control" id="hr_contact" v-model="form.hr_contact" />
                </div>
                <div class="col-md-6">
                    <label for="website" class="form-label">Website</label>
                    <input type="url" class="form-control" id="website" v-model="form.website" />
                </div>
                <div class="col-12">
                    <label for="description" class="form-label">Company Description</label>
                    <textarea class="form-control" id="description" v-model="form.description" rows="3"></textarea>
                </div>
                <div class="col-12">
                    <button class="btn btn-primary">Save Profile</button>
                </div>
            </form>
        </div>
    </div>
</template>

<script>
import AlertBox from "../components/AlertBox.vue";
import { apiFetch  } from "../services/api";

export default {
    name: "CompanyProfileView",
    components: { AlertBox },
    data() {
        return {
            form: {
                name: "",
                industry: "",
                location: "",
                hr_contact: "",
                website: "",
                description: ""
            },
            message: "",
            messageType: 'info',
        };
    },
    methods: {
        async loadProfile() {
            try {
                this.form = await apiFetch("/company/profile");
            } catch (error) {
                this.message = error.message;
                this.messageType = "danger";
            }
        },
        async saveProfile() {
            try {
                const data = await apiFetch("/company/profile", {
                    method: "PUT",
                    body: this.form,
                });
                this.message = data.message;
                this.messageType = "success";
            } catch (error) {
                this.message = error.message;
                this.messageType = "danger";
            }
        },
    },
    mounted() {
        this.loadProfile();
    },
};
</script>