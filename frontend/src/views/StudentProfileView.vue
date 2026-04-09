<template>
    <div class="row">
        <div class="col-lg-8">
            <div class="page-card mb-4">
                <h2 class="mb-3">Student Profile</h2>
                <AlertBox :message="message" :type="messageType" />

                <form @submit.prevent="saveProfile" class="row g-3">
                    <div class="col-md-6">
                        <label for="name" class="form-label">Name</label>
                        <input type="text" class="form-control" id="name" v-model="form.name" />
                    </div>
                    <div class="col-md-6">
                        <label for="roll_no" class="form-label">Roll Number</label>
                        <input type="text" class="form-control" id="roll_no" v-model="form.roll_no" />
                    </div>
                    <div class="col-md-6">
                        <label for="branch" class="form-label">Branch</label>
                        <input type="text" class="form-control" id="branch" v-model="form.branch" />
                    </div>
                    <div class="col-md-4">
                        <label for="cgpa" class="form-label">CGPA</label>
                        <input type="number" step="0.01" min="0" max="10" class="form-control" id="cgpa"
                            v-model.number="form.cgpa" />
                    </div>
                    <div class="col-md-4">
                        <label for="year" class="form-label">Year</label>
                        <input type="number" min="1" max="42" class="form-control" id="year"
                            v-model.number="form.year" />
                    </div>
                    <div class="col-md-5">
                        <label for="phone" class="form-label">Phone Number</label>
                        <input type="text" class="form-control" id="phone" v-model.trim="form.phone" />
                    </div>
                    <div class="col-12">
                        <label for="skills" class="form-label">Skills</label>
                        <textarea class="form-control" id="skills" v-model='form.skills' rows='2'></textarea>
                    </div>
                    <div class="col-12">
                        <label for="education_details" class="form-label">Education Details</label>
                        <textarea class="form-control" id="education_details" v-model="form.education" rows='2'
                            placeholder="Education details (e.g. 10th, 12th, B.Tech details)"></textarea>
                    </div>
                    <div class="col-12">
                        <button class="btn btn-primary">Save Profile</button>
                    </div>
                </form>
            </div>

            <div class="page-card">
                <h5 class="mb-3">Upload Resume</h5>
                <form @submit.prevent="uploadResume">
                    <div class="mb-3">
                        <input ref="resumeFile" type="file" class="form-control">
                    </div>
                    <button class="btn btn-outline-primary">Upload</button>
                    <template v-if="form.resume_filename">
                        <div class="small-text mt-2">Current file: {{ form.resume_filename }}</div>
                        <button type="button" class="btn btn-sm btn-outline-primary mt-2"
                            @click="openResume(form.resume_filename)">
                            View Resume
                        </button>
                    </template>
                </form>
            </div>
        </div>
    </div>
</template>

<script>
import AlertBox from "../components/AlertBox.vue";
import { apiFetch } from "../services/api";

export default {
    name: "StudentProfileView",
    components: { AlertBox },
    data() {
        return {
            form: {
                name: "",
                roll_no: "",
                branch: "",
                cgpa: null,
                year: null,
                phone: "",
                skills: "",
                education: "",
                resume_filename: ""
            },
            message: "",
            messageType: 'info',
        };
    },
    methods: {
        openResume(filename) {
            window.open(`http://localhost:5000/api/student/resume/${filename}`, "_blank");
        },
        async loadProfile() {
            try {
                this.form = await apiFetch("/student/profile");
            } catch (error) {
                this.message = error.message;
                this.messageType = "danger";
            }
        },
        async saveProfile() {
            try {
                const data = await apiFetch("/student/profile", {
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
        async uploadResume() {
            const file = this.$refs.resumeFile.files[0];
            if (!file) {
                this.message = "Please select a resume file to upload.";
                this.messageType = "warning";
                return;
            }

            const formData = new FormData();
            formData.append("resume", file);

            try {
                const data = await apiFetch("/student/profile/resume", {
                    method: "POST",
                    body: formData,
                });
                this.message = data.message;
                this.messageType = "success";
                this.loadProfile();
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