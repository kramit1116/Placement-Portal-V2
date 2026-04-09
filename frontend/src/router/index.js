import { createRouter, createWebHistory } from 'vue-router';
import { getAuth, getDashboardRoute} from "../services/api";

import LoginView  from '../views/LoginView.vue';
import StudentRegisterView from '../views/StudentRegisterView.vue';
import CompanyRegisterView from '../views/CompanyRegisterView.vue';
import AdminDashboardView from '../views/AdminDashboardView.vue';
import CompanyDashboardView from '../views/CompanyDashboardView.vue';
import StudentDashboardView from '../views/StudentDashboardView.vue';
import AdminCompaniesView from '../views/AdminCompaniesView.vue';
import CompanyDrivesView from '../views/CompanyDrivesView.vue';
import AdminDrivesView from '../views/AdminDrivesView.vue';
import StudentDrivesView from "../views/StudentDrivesView.vue";
import CompanyProfileView from "../views/CompanyProfileView.vue";
import StudentProfileView from "../views/StudentProfileView.vue";
import StudentApplicationsView from "../views/StudentApplicationsView.vue";
import CompanyDriveApplicationsView from "../views/CompanyDriveApplicationsView.vue";
import AdminStudentsView from "../views/AdminStudentsView.vue";
import AdminApplications from "../views/AdminApplicationsView.vue";
import StudentPlacementsView from "../views/StudentPlacementsView.vue";

const routes = [
  {
    path: "/",
    redirect: () => {
      const auth = getAuth();
      return auth?.user ? getDashboardRoute(auth.user.role) : "/login";
    },
  },
  {path: "/login", component: LoginView},
  {path: "/register/student", component: StudentRegisterView},
  {path: "/register/company", component: CompanyRegisterView},

  {path: "/admin/dashboard", component: AdminDashboardView, meta: { role: "admin" }},
  {path: "/admin/companies", component: AdminCompaniesView, meta: { role: "admin"}},
  {path: "/admin/drives", component: AdminDrivesView, meta: { role: "admin"}},
  {path: "/admin/students", component: AdminStudentsView, meta: { role: "admin" }},
  {path: "/admin/applications", component: AdminApplications, meta: { role: "admin"}},

  {path: "/company/dashboard", component: CompanyDashboardView, meta: { role: "company" }},
  {path: "/company/drives", component: CompanyDrivesView, meta: { role: "company" }},
  {path: '/company/profile', component: CompanyProfileView, meta: { role: "company"}},
  {path: "/company/drives/:id/applications", component: CompanyDriveApplicationsView, meta: { role: "company" }},

  {path: "/student/dashboard", component: StudentDashboardView, meta: { role: "student" }},
  {path: "/student/drives", component: StudentDrivesView, meta: { role: "student" }},
  {path: '/student/profile', component: StudentProfileView, meta: { role: "student"}},
  {path: '/student/applications', component: StudentApplicationsView, meta: { role: "student"}},
  {path: '/student/placements', component: StudentPlacementsView, meta: { role: "student" }}

]
const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  const auth = getAuth();
  if (!to.meta.role) {
    next();
    return;
  }

  if (!auth || !auth.user) {
    next("/login");
    return;
  }

  if (auth.user.role !== to.meta.role) {
    next(getDashboardRoute(auth.user.role));
    return;
  }
  next();
});

export default router;
