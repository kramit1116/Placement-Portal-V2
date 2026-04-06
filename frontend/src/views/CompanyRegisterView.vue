<template>
    <div class="row justify-content-center">
        <div class="col-lg-8">
            <div class="page-card">
                <h2 class="mb-3">Company Registration </h2>
                <AlertBox :message="message" :type="messageType" />

                <form @submit.prevent="submitForm" class="row g-3">
                    <div class="col-md-6">
                        <label for="name" class="form-label">Company Name *</label>
                        <input type="text" class="form-control" id="name" v-model="form.name" required />
                    </div>
                    <div class="col-md-6">
                        <label for="email" class="form-label">Email *</label>
                        <input type="email" class="form-control" id="email" v-model="form.email" required />
                    </div>
                    <div class="col-md-6">
                        <label for="password" class="form-label">Password *</label>
                        <input type="password" class="form-control" id="password" v-model="form.password" required />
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
                        <button class="btn btn-primary" :disabled="loading">
                            {{ loading ? "Registering..." : "Register" }}
                        </button>
                    </div>
                </form>
            </div>
        </div>
    </div>
</template>

<script>
import AlertBox from "../components/AlertBox.vue";
import { apiFetch } from "../services/api";

export default {
    name: "CompanyRegisterView",
    components: {
        AlertBox,
    },
    data() {
        return {
            form: {
                name: "",
                email: "",
                password: "",
                industry: "",
                location: "",
                hr_contact: "",
                website: "",
                description: "",
            },
            loading: false,
            message: "",
            messageType: "info",
        };
    },
    methods: {
        async submitForm() {
            this.loading = true;
            this.message = "";
            try {
                const data = await apiFetch("/auth/register/company", {
                    method: "POST",
                    body: this.form,
                });
                this.message = data.message;
                this.messageType = "success";
                this.$router.push("/login");
            } catch (error) {
                this.message = error.message;
                this.messageType = "danger";
            } finally {
                this.loading = false;
            }
        },
    },
};
</script>