import { createRouter, createWebHistory } from 'vue-router'
import { authState, homeFor, restoreSession } from '../stores/auth'
import LandingPage from '../pages/LandingPage.vue'
import LoginPage from '../pages/auth/LoginPage.vue'
import RegisterPage from '../pages/auth/RegisterPage.vue'
import WorkspaceLayout from '../layouts/WorkspaceLayout.vue'
import OverviewPage from '../pages/user/OverviewPage.vue'
import TasksPage from '../pages/user/TasksPage.vue'
import AdminOverviewPage from '../pages/admin/AdminOverviewPage.vue'
import UsersPage from '../pages/admin/UsersPage.vue'
import AnalyticsPage from '../pages/admin/AnalyticsPage.vue'
import ProfilePage from '../pages/ProfilePage.vue'

const router = createRouter({
  history: createWebHistory(),
  scrollBehavior() {
    return { top: 0 }
  },
  routes: [
    { path: '/', name: 'landing', component: LandingPage, meta: { title: 'TaskFlow', public: true } },
    { path: '/login', name: 'login', component: LoginPage, meta: { title: 'Sign in', public: true, guest: true } },
    { path: '/register', name: 'register', component: RegisterPage, meta: { title: 'Create account', public: true, guest: true } },
    {
      path: '/app',
      component: WorkspaceLayout,
      meta: { requiresAuth: true, shell: 'user' },
      children: [
        { path: '', name: 'overview', component: OverviewPage, meta: { title: 'Overview' } },
        { path: 'tasks', name: 'tasks', component: TasksPage, meta: { title: 'My tasks' } },
        { path: 'profile', name: 'profile', component: ProfilePage, meta: { title: 'Profile' } },
      ],
    },
    {
      path: '/admin',
      component: WorkspaceLayout,
      meta: { requiresAuth: true, requiresAdmin: true, shell: 'admin' },
      children: [
        { path: '', name: 'admin', component: AdminOverviewPage, meta: { title: 'Admin overview' } },
        { path: 'users', name: 'admin-users', component: UsersPage, meta: { title: 'Users' } },
        { path: 'analytics', name: 'admin-analytics', component: AnalyticsPage, meta: { title: 'Analytics' } },
        { path: 'profile', name: 'admin-profile', component: ProfilePage, meta: { title: 'Profile' } },
      ],
    },
    { path: '/:pathMatch(.*)*', redirect: '/' },
  ],
})

router.beforeEach(async (to) => {
  if (!authState.ready) {
    await restoreSession()
  }
  const requiresAuth = to.matched.some((record) => record.meta.requiresAuth)
  const requiresAdmin = to.matched.some((record) => record.meta.requiresAdmin)
  if (requiresAuth && !authState.user) {
    return { name: 'login', query: { redirect: to.fullPath } }
  }
  if (requiresAdmin && authState.user?.role !== 'admin') {
    sessionStorage.setItem('taskflow.notice', 'You do not have access to that page.')
    return { path: '/app' }
  }
  if (to.meta.guest && authState.user) {
    return homeFor(authState.user)
  }
  return true
})

router.afterEach((to) => {
  document.title = to.name === 'landing' || !to.meta.title ? 'TaskFlow' : `${to.meta.title} · TaskFlow`
})

export default router
