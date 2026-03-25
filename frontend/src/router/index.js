import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    // Auth
    { path: '/login', name: 'login', component: () => import('@/views/LoginView.vue'), meta: { guest: true } },
    { path: '/register', name: 'register', component: () => import('@/views/RegisterView.vue'), meta: { guest: true } },
    { path: '/invitations/:token/accept', name: 'accept-invitation', component: () => import('@/views/AcceptInvitationView.vue') },

    // App
    {
      path: '/',
      component: () => import('@/views/AppLayout.vue'),
      meta: { requiresAuth: true },
      children: [
        { path: '', name: 'dashboard', component: () => import('@/views/DashboardView.vue') },
        { path: 'clubs/new', name: 'club-create', component: () => import('@/views/ClubCreateView.vue') },
        {
          path: 'clubs/:id',
          name: 'club',
          component: () => import('@/views/ClubView.vue'),
          children: [
            { path: '', redirect: { name: 'club-feed' } },
            { path: 'feed', name: 'club-feed', component: () => import('@/views/club/ClubFeedView.vue') },
            { path: 'books', name: 'club-books', component: () => import('@/views/club/ClubBooksView.vue') },
            { path: 'meetings', name: 'club-meetings', component: () => import('@/views/club/ClubMeetingsView.vue') },
            { path: 'members', name: 'club-members', component: () => import('@/views/club/ClubMembersView.vue') },
          ]
        },
      ]
    },
    { path: '/:pathMatch(.*)*', redirect: '/' },
  ],
  scrollBehavior: () => ({ top: 0 }),
})

router.beforeEach((to) => {
  const auth = useAuthStore()
  if (to.meta.requiresAuth && !auth.isAuthenticated) return { name: 'login' }
  if (to.meta.guest && auth.isAuthenticated) return { name: 'dashboard' }
})

export default router
