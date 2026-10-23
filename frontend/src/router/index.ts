import { createRouter, createWebHistory } from 'vue-router'
import { useAdminStore } from '../stores/adminStore'

const HomeView = () => import('../views/HomeView.vue')
const ServicesView = () => import('../views/ServicesView.vue')
const LookbookView = () => import('../views/LookbookView.vue')
const BookingView = () => import('../views/BookingView.vue')
const MyBookingsView = () => import('../views/MyBookingsView.vue')
const AdminLoginView = () => import('../views/AdminLoginView.vue')
const AdminView = () => import('../views/AdminView.vue')

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      name: 'home',
      component: HomeView,
    },
    {
      path: '/services',
      name: 'services',
      component: ServicesView,
    },
    {
      path: '/looks',
      name: 'looks',
      component: LookbookView,
    },
    {
      path: '/book/:serviceId?',
      name: 'book',
      component: BookingView,
      props: true,
    },
    {
      path: '/bookings',
      name: 'my-bookings',
      component: MyBookingsView,
    },
    {
      path: '/admin/login',
      name: 'admin-login',
      component: AdminLoginView,
    },
    {
      path: '/admin',
      name: 'admin',
      component: AdminView,
      meta: { requiresAuth: true },
    },
  ],
})

router.beforeEach((to, _from, next) => {
  const adminStore = useAdminStore()
  
  // Restore token from localStorage before checking auth state
  // This ensures persistence across page navigations
  adminStore.restoreTokenFromStorage()
  
  if (to.meta.requiresAuth && !adminStore.isAuthenticated.value) {
    next('/admin/login')
  } else {
    next()
  }
})

export default router
