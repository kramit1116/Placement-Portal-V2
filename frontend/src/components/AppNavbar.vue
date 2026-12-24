<template>
    <nav class="navbar navbar-expand-lg bg-white border-bottom mb-4">
        <div class="container">
            <router-link class="navbar-brand fw-bold text-primary" to="/"><i class="bi bi-briefcase-fill"></i> Placement Portal V2</router-link>
            <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#mainNavbar">
                <span class="navbar-toggler-icon"></span>
            </button>

            <div class="collapse navbar-collapse" id="mainNavbar">
                <ul class="navbar-nav me-auto mb-2 mb-lg-0" v-if="auth">
                    <template v-if="role === 'admin'">
                        <li class="nav-item"><router-link class="nav-link" to="/admin/dashboard">Dashboard</router-link></li>
                        <li class="nav-item"><router-link class="nav-link" to="/admin/students">Students</router-link></li>
                        <li class="nav-item"><router-link class="nav-link" to="/admin/companies">Companies</router-link></li>
                        <li class="nav-item"><router-link class="nav-link" to="/admin/drives">Drives</router-link></li>
                        <li class="nav-item"><router-link class="nav-link" to="/admin/applications">Applications</router-link></li>
                    </template>
                    <template v-if="role === 'student'">
                        <li class="nav-item"><router-link class="nav-link" to="/student/dashboard">Dashboard</router-link></li>
                        <li class="nav-item"><router-link class="nav-link" to="/student/profile">Profile</router-link></li>
                        <li class="nav-item"><router-link class="nav-link" to="/student/drives">Drives</router-link></li>
                        <li class="nav-item"><router-link class="nav-link" to="/student/applications">Applications</router-link></li>
                        <li class="nav-item"><router-link class="nav-link" to="/student/placements">Placements</router-link></li>
                    </template>
                    <template v-if="role === 'company'">
                        <li class="nav-item"><router-link class="nav-link" to="/company/dashboard">Dashboard</router-link></li>
                        <li class="nav-item"><router-link class="nav-link" to="/company/profile">Profile</router-link></li>
                        <li class="nav-item"><router-link class="nav-link" to="/company/drives">Drives</router-link></li>
                    </template>
                </ul>

                <div class="d-flex gap-2" v-if="auth">
                    <span class="navbar-text">{{ auth.user.email }}</span>
                    <button class="btn btn-outline-danger btn-sm" @click="logout">Logout</button>
                </div>

                <div class="d-flex gap-2" v-else>
                    <router-link class="btn btn-outline-primary btn-sm" to="/login">Login</router-link>
                    <router-link class="btn btn-primary btn-sm" to="/register/student">Student Register</router-link>
                    <router-link class="btn btn-secondary btn-sm" to="/register/company">Company Register</router-link>
                </div>
            </div>
        </div>
    </nav>
</template>

<script>
import { getAuth, clearAuth} from "../services/api";
export default {
    name: "Navbar",
    data() {
        return {
            auth: getAuth(),
        };
    },
    computed: {
        role() {
            return this.auth && this.auth.user ? this.auth.user.role : "";
        },
    },
    methods: {
        syncAuth() {
            this.auth = getAuth();
        },
        logout() {
            clearAuth();
            this.$router.push("/login");
        },
    },
    mounted() {
        window.addEventListener("auth-changed", this.syncAuth);
    },
    beforeUnmount() {
        window.removeEventListener("auth-changed", this.syncAuth);
    }
};
</script>