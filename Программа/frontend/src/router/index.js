import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/login',
      name: 'login',
      component: () => import('@/views/LoginView.vue'),
      meta: { guest: true },
    },

    // ─── Администратор ───────────────────────────────────────────────────────
    {
      path: '/admin',
      component: () => import('@/components/AppLayout.vue'),
      meta: { requiresAuth: true, role: 'admin' },
      children: [
        { path: '', redirect: '/admin/users' },
        { path: 'users', name: 'admin-users', component: () => import('@/views/admin/UsersView.vue') },
        { path: 'groups', name: 'admin-groups', component: () => import('@/views/admin/GroupsView.vue') },
        { path: 'disciplines', name: 'admin-disciplines', component: () => import('@/views/admin/DisciplinesView.vue') },
        { path: 'profile', name: 'admin-profile', component: () => import('@/views/ProfileView.vue') },
      ],
    },

    // ─── Преподаватель ───────────────────────────────────────────────────────
    {
      path: '/teacher',
      component: () => import('@/components/AppLayout.vue'),
      meta: { requiresAuth: true, role: 'teacher' },
      children: [
        { path: '', redirect: '/teacher/assignments' },
        { path: 'assignments', name: 'teacher-assignments', component: () => import('@/views/teacher/AssignmentsView.vue') },
        { path: 'grades', name: 'teacher-grades', component: () => import('@/views/teacher/GradesView.vue') },
        { path: 'groups', name: 'teacher-groups', component: () => import('@/views/teacher/GroupsView.vue') },
        { path: 'profile', name: 'teacher-profile', component: () => import('@/views/ProfileView.vue') },
      ],
    },

    // ─── Студент ─────────────────────────────────────────────────────────────
    {
      path: '/student',
      component: () => import('@/components/AppLayout.vue'),
      meta: { requiresAuth: true, role: 'student' },
      children: [
        { path: '', redirect: '/student/assignments' },
        { path: 'assignments', name: 'student-assignments', component: () => import('@/views/student/AssignmentsView.vue') },
        { path: 'grades', name: 'student-grades', component: () => import('@/views/student/GradesView.vue') },
        { path: 'group', name: 'student-group', component: () => import('@/views/student/GroupView.vue') },
        { path: 'profile', name: 'student-profile', component: () => import('@/views/ProfileView.vue') },
      ],
    },

    { path: '/', redirect: '/login' },
    { path: '/:pathMatch(.*)*', redirect: '/login' },
  ],
})

router.beforeEach((to, _, next) => {
  const auth = useAuthStore()

  if (to.meta.guest) {
    if (auth.isAuthenticated) return next(roleHome(auth.role))
    return next()
  }

  if (to.meta.requiresAuth && !auth.isAuthenticated) {
    return next('/login')
  }

  if (to.meta.role && auth.role !== to.meta.role && auth.role !== 'admin') {
    return next(roleHome(auth.role))
  }

  next()
})

function roleHome(role) {
  if (role === 'admin') return '/admin'
  if (role === 'teacher') return '/teacher'
  return '/student'
}

export default router
