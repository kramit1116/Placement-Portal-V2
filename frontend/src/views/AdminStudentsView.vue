<template>
    <div>
        <div class="d-flex justify-content-between align-items-center mb-3">
            <h2 class="mb-0">Manage Students</h2>
            <button class="btn btn-outline-primary" @click="loadStudents">Search</button>
        </div>

        <AlertBox :message="message" :type="messageType" />

        <div class="page-card mb-3">
            <label class="form-label">Search</label>
            <input v-model="search" class="form-control" placeholder="Student name, roll no or branch" />
        </div>

        <div class="page-card table-responsive">
            <table class="table align-middle">
                <thead>
                    <tr>
                        <th>Name</th>
                        <th>Roll No</th>
                        <th>Branch</th>
                        <th>CGPA</th>
                        <th>Flags</th>
                        <th>Actions</th>
                    </tr>
                </thead>
                <tbody>
                    <tr v-for="student in students" :key="student.id">
                        <td>{{ student.name }}</td>
                        <td>{{ student.roll_no }}</td>
                        <td>{{ student.branch }}</td>
                        <td>{{ student.cgpa }}</td>
                        <td>
                            <div>Active: {{ student.is_active ? "Yes" : "No" }}</div>
                        </td>
                        <td class="d-flex gap-2 flex-wrap">
                            <button class="btn btn-outline-danger btn-sm"
                                @click="runAction(student.id, 'blacklist')">Blacklist</button>
                            <button class="btn btn-outline-secondary btn-sm"
                                @click="runAction(student.id, 'unblacklist')">Unblacklist</button>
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
  name: "AdminStudentsView",
  components: { AlertBox },
  data() {
    return {
      search: "",
      students: [],
      message: "",
      messageType: "info",
    };
  },
  methods: {
    async loadStudents() {
      const params = new URLSearchParams();
      if (this.search) {
        params.append("search", this.search);
      }

      try {
        this.students = await apiFetch(`/admin/students?${params.toString()}`);
      } catch (error) {
        this.message = error.message;
        this.messageType = "danger";
      }
    },
    async runAction(id, action) {
      try {
        const data = await apiFetch(`/admin/students/${id}/action`, {
          method: "POST",
          body: { action },
        });
        this.message = data.message;
        this.messageType = "success";
        this.loadStudents();
      } catch (error) {
        this.message = error.message;
        this.messageType = "danger";
      }
    },
  },
  mounted() {
    this.loadStudents();
  },
};
</script>