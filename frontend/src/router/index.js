import { nextTick } from 'vue'
import { createRouter, createWebHistory } from 'vue-router'
import { getAuth, getDashboardRoute, getRole, session } from '../services/api'
import { pwa } from '../services/pwa'

import LoginView from '../views/LoginView.vue'
import StudentRegisterView from '../views/StudentRegisterView.vue'
import CompanyRegisterView from '../views/CompanyRegisterView.vue'
import AdminDashboardView from '../views/AdminDashboardView.vue'
import CompanyDashboardView from '../views/CompanyDashboardView.vue'
import StudentDashboardView from '../views/StudentDashboardView.vue'
import AdminCompaniesView from '../views/AdminCompaniesView.vue'
import CompanyDrivesView from '../views/CompanyDrivesView.vue'
import AdminDrivesView from '../views/AdminDrivesView.vue'
import StudentDrivesView from '../views/StudentDrivesView.vue'
import CompanyProfileView from '../views/CompanyProfileView.vue'
import StudentProfileView from '../views/StudentProfileView.vue'
import StudentApplicationsView from '../views/StudentApplicationsView.vue'
import CompanyDriveApplicationsView from '../views/CompanyDriveApplicationsView.vue'
import AdminStudentsView from '../views/AdminStudentsView.vue'
import AdminApplicationsView from '../views/AdminApplicationsView.vue'
import AdminMailView from '../views/AdminMailView.vue'
import StudentPlacementsView from '../views/StudentPlacementsView.vue'
import NotFoundView from '../views/NotFoundView.vue'

const home = () => getDashboardRoute(getRole())

const routes = [
  { path: '/', redirect: home },
  { path: '/login', component: LoginView, meta: { title: 'Log in', guest: true } },
  { path: '/register/student', component: StudentRegisterView, meta: { title: 'Register as a student', guest: true } },
  { path: '/register/company', component: CompanyRegisterView, meta: { title: 'Register a company', guest: true } },

  { path: '/admin/dashboard', component: AdminDashboardView, meta: { role: 'admin', title: 'Today' } },
  { path: '/admin/companies', component: AdminCompaniesView, meta: { role: 'admin', title: 'Companies' } },
  { path: '/admin/drives', component: AdminDrivesView, meta: { role: 'admin', title: 'Drives' } },
  { path: '/admin/students', component: AdminStudentsView, meta: { role: 'admin', title: 'Students' } },
  { path: '/admin/applications', component: AdminApplicationsView, meta: { role: 'admin', title: 'Applications' } },
  { path: '/admin/mail', component: AdminMailView, meta: { role: 'admin', title: 'Mail' } },

  { path: '/company/dashboard', component: CompanyDashboardView, meta: { role: 'company', title: 'Today' } },
  { path: '/company/drives', component: CompanyDrivesView, meta: { role: 'company', title: 'Drives' } },
  { path: '/company/profile', component: CompanyProfileView, meta: { role: 'company', title: 'Company profile' } },
  {
    path: '/company/drives/:id/applications',
    component: CompanyDriveApplicationsView,
    meta: { role: 'company', title: 'Candidates' },
  },

  { path: '/student/dashboard', component: StudentDashboardView, meta: { role: 'student', title: 'Today' } },
  { path: '/student/drives', component: StudentDrivesView, meta: { role: 'student', title: 'Drives' } },
  { path: '/student/profile', component: StudentProfileView, meta: { role: 'student', title: 'Profile' } },
  { path: '/student/applications', component: StudentApplicationsView, meta: { role: 'student', title: 'Applications' } },
  { path: '/student/placements', component: StudentPlacementsView, meta: { role: 'student', title: 'Placements' } },

  { path: '/:path(.*)*', component: NotFoundView, meta: { title: 'Not found' } },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior(to, from, saved) {
    if (saved) return saved
    return to.path === from.path ? false : { top: 0 }
  },
})

router.beforeEach((to) => {
  const role = getAuth() ? getRole() : ''
  if (to.meta.guest && role) return home()
  if (!to.meta.role || to.meta.role === role) return true
  if (!role) {
    session.next = to.fullPath
    return '/login'
  }
  return home()
})

// A new version is there: the next change of view is a good moment to load it, nothing half typed is lost.
router.beforeEach((to, from) => {
  if (pwa.updated && from.matched.length && to.path !== from.path) {
    window.location.assign(to.fullPath)
    return false
  }
})

// The browser draws the way from one view to the next, and the marker in the menu slides along.
router.beforeResolve((to, from) => {
  const calm = window.matchMedia('(prefers-reduced-motion: reduce)').matches
  if (calm || document.hidden || !document.startViewTransition || !from.matched.length || to.path === from.path) return
  return new Promise((go) => {
    const transition = document.startViewTransition(async () => {
      go()
      await new Promise((done) => {
        const stop = router.afterEach(() => {
          stop()
          nextTick(done)
        })
      })
    })
    transition.ready.catch(() => {})
    transition.finished.catch(() => {})
  })
})

router.afterEach((to) => {
  document.title = to.meta.title ? `${to.meta.title} | Placement Portal` : 'Placement Portal'
})

export default router
