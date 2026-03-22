import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', redirect: '/dashboard' },
    { path: '/login', name: 'Login', component: () => import('@/views/LoginView.vue'), meta: { guest: true } },
    { path: '/register', name: 'Register', component: () => import('@/views/RegisterView.vue'), meta: { guest: true } },
    { path: '/mfa-setup', name: 'MfaSetup', component: () => import('@/views/MfaSetupView.vue'), meta: { requiresAuth: true } },
    { path: '/mfa-verify', name: 'MfaVerify', component: () => import('@/views/MfaVerifyView.vue'), meta: { mfaPending: true } },
    { path: '/dashboard', name: 'Dashboard', component: () => import('@/views/DashboardView.vue'), meta: { requiresAuth: true } },
  ],
})

router.beforeEach((to, _from, next) => {
  const auth = useAuthStore()
  if (to.meta.requiresAuth && !auth.isAuthenticated) {
    next('/login')
  } else if (to.meta.guest && auth.isAuthenticated && !auth.hasMfaPending) {
    next('/dashboard')
  } else if (to.meta.mfaPending && !auth.tempToken) {
    next('/login')
  } else {
    next()
  }
})

export default router
