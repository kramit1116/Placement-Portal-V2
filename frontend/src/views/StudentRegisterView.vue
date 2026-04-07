<template>
    <div class="row justify-content-center">
        <div class="col-lg-8">
            <div class="page-card">
                <h2 class="mb-3">Student Registration </h2>
                <AlertBox :message="message" :type="messageType" />

                <form @submit.prevent="submitForm" class="row g-3">
                    <div class="col-md-6">
                        <label for="name" class="form-label">Name *</label>
                        <input type="text" class="form-control" id="name" v-model="form.name" required>
                    </div>
                    <div class="col-md-6">
                        <label for="email" class="form-label">Email *</label>
                        <input type="email" class="form-control" id="email" v-model="form.email" required>
                    </div>
                    <div class="col-md-6">
                        <label for="password" class="form-label">Password *</label>
                        <input type="password" class="form-control" id="password" v-model="form.password" required>
                    </div>
                    <div class="col-md-6">
                        <label for="roll_no" class="form-label">Roll Number *</label>
                        <input type="text" class="form-control" id="roll_no" v-model="form.roll_no" required>
                    </div>
                    <div class="col-md-4">
                        <label for="branch" class="form-label">Branch *</label>
                        <input type="text" class="form-control" id="branch" v-model="form.branch" required>
                    </div>
                    <div class="col-md-4">
                        <label for="cgpa" class="form-label">CGPA *</label>
                        <input type="number" step="0.01" min="0" max="10" class="form-control" id="cgpa" v-model="form.cgpa" required>
                    </div>
                    <div class="col-md-4">
                        <label for="year" class="form-label">Year *</label>
                        <input type="number" min="1" max="42" class="form-control" id="year" v-model="form.year" required>
                    </div>                    <div class="col-md-5">
                        <label for="phone" class="form-label">Phone Number</label>
                        <input type="text" class="form-control" id="phone" v-model="form.phone">
                    </div>
                    <div class="col-12">
                        <label for="skills" class="form-label">Skills</label>
                        <textarea class="form-control" id="skills" v-model="form.skills" rows="2"></textarea>
                    </div>
                    <div class="col-12">
                        <label for="education" class="form-label">Education Details</label>
                        <textarea class="form-control" id="education" v-model="form.education" rows="2"
                            placeholder="Education details (e.g. 10th, 12th, B.Tech details)"></textarea>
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
    name: "StudentRegisterView",
    components: { AlertBox },
    data() {
        return {
            form: {
                name: "",
                email: "",
                password: "",
                roll_no: "",
                branch: "",
                cgpa: null,
                year: null,
                phone: "",
                skills: "",
                education: "",
            },
            message: "",
            messageType: "info",
            loading: false,
        }
    },
    methods: {
        async submitForm() {
            this.loading = true;
            this.message = "";
            try {
                const data = await apiFetch("/auth/register/student", {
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
        }
    }
}

</script>