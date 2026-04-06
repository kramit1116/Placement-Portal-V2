<template>
    <div class="row justify-content-center">
        <div class="col-lg-6">
            <div class="page-card">
                <h2 class="mb-3">Login</h2>
                <AlertBox :message="message" :type="messageType" />

                <form @submit.prevent="submitLogin">
                    <div class="mb-3">
                        <label for="email" class="form-label">Email</label>
                        <input type="email" class="form-control" id="email" v-model="form.email" required />
                    </div>
                    <div class="mb-3">
                        <label for="password" class="form-label">Password</label>
                        <input type="password" class="form-control" id="password" v-model="form.password" required />
                    </div>
                    <button type="submit" class="btn btn-primary" :disabled="loading">
                        {{ loading ? "Logging in..." : "Login" }}
                    </button>
                </form>
                <hr />
                <p class="small-text mb-2">Demo admin login: kramit1116@gmail.com / 123</p>
                <div class="d-flex gap-2 flex-wrap">
                    <router-link class="btn btn-outline-primary btn-sm" to="/register/student">Student Register</router-link>
                    <router-link class="btn btn-outline-secondary btn-sm" to="/register/company">Company Register</router-link>
                </div>
            </div>
        </div>
    </div>
</template>

<script>
import AlertBox from "../components/AlertBox.vue";
import { apiFetch, getDashboardRoute, saveAuth } from "../services/api";

export default {
    name: "LoginView",
    components: {AlertBox},
    data() {
        return {
            form: {
                email: "",
                password: "",
            },
            message: "",
            messageType: "info",
            loading: false,
        };
    },
    methods: {
        async submitLogin() {
            this.loading = true;
            this.message = "";
            try {
                const data = await apiFetch("/auth/login", {
                    method: 'POST',
                    body: this.form,
                });
                saveAuth(data);
                this.$router.push(getDashboardRoute(data.user.role));
            }   catch (error) {
                this.message = error.message;
                this.messageType = "danger";
            } finally {
                this.loading = false;
            }
        },
    },
};
</script>