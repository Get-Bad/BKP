<template>
  <div class="layout">
    <aside class="sidebar">
      <div class="sidebar-header">
        <div class="sidebar-name">{{ shortName }}</div>
        <span :class="['badge', roleBadge]">{{ roleLabel }}</span>
      </div>
      <nav>
        <RouterLink
          v-for="item in navItems"
          :key="item.to"
          :to="item.to"
          :class="{ active: $route.path.startsWith(item.to) }"
        >
          {{ item.label }}
        </RouterLink>
      </nav>
      <div class="sidebar-footer">
        <button class="theme-toggle" @click="toggleTheme" :title="isDark ? 'Светлая тема' : 'Тёмная тема'">
          <span class="theme-icon">{{ isDark ? '☀️' : '🌙' }}</span>
          <span class="theme-label">{{ isDark ? 'Светлая тема' : 'Тёмная тема' }}</span>
        </button>
      </div>
    </aside>
    <div class="main-wrapper">
      <div class="main-content">
        <RouterView />
      </div>
      <footer class="app-footer">
        <div class="footer-inner">
          <div class="footer-left">
            <span class="footer-title">EduManager</span>
            <span class="footer-desc">Информационная система управления образовательными процессами</span>
          </div>
          <div class="footer-center">
            <span class="footer-label">Техническая поддержка</span>
            <a href="mailto:n.s.shulapov@edu.mtuci.ru" class="footer-email">n.s.shulapov@edu.mtuci.ru</a>
          </div>
          <div class="footer-right">
            <span class="footer-copy">© 2026 Шулапов Н.С.</span>
            <span class="footer-uni">МТУСИ · ВКР</span>
          </div>
        </div>
      </footer>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()

// ─── Тема ────────────────────────────────────────────────────────────────────
const isDark = ref(false)

function applyTheme(dark) {
  isDark.value = dark
  document.documentElement.setAttribute('data-theme', dark ? 'dark' : 'light')
  localStorage.setItem('theme', dark ? 'dark' : 'light')
}

function toggleTheme() {
  applyTheme(!isDark.value)
}

onMounted(() => {
  const saved = localStorage.getItem('theme')
  applyTheme(saved === 'dark')
})

const shortName = computed(() => {
  const name = auth.user?.full_name || ''
  const parts = name.trim().split(/\s+/)
  const last = parts[0] || ''
  const firstI = parts[1]?.[0] ? parts[1][0] + '.' : ''
  const patronI = parts[2]?.[0] ? parts[2][0] + '.' : ''
  return `${last} ${firstI}${patronI}`.trim()
})

const roleLabel = computed(() => {
  if (auth.isAdmin) return 'Администратор'
  if (auth.isTeacher) return 'Преподаватель'
  return 'Студент'
})

const roleBadge = computed(() => {
  if (auth.isAdmin) return 'badge-admin'
  if (auth.isTeacher) return 'badge-teacher'
  return 'badge-student'
})

const navItems = computed(() => {
  if (auth.isAdmin) {
    return [
      { to: '/admin/users', label: 'Пользователи' },
      { to: '/admin/groups', label: 'Учебные группы' },
      { to: '/admin/disciplines', label: 'Дисциплины' },
      { to: '/admin/profile', label: 'Профиль' },
    ]
  }
  if (auth.isTeacher) {
    return [
      { to: '/teacher/assignments', label: 'Задания' },
      { to: '/teacher/grades', label: 'Успеваемость' },
      { to: '/teacher/groups', label: 'Учебные группы' },
      { to: '/teacher/profile', label: 'Профиль' },
    ]
  }
  return [
    { to: '/student/assignments', label: 'Задания' },
    { to: '/student/grades', label: 'Успеваемость' },
    { to: '/student/group', label: 'Моя группа' },
    { to: '/student/profile', label: 'Профиль' },
  ]
})
</script>

<style scoped>
/* ─── Обёртка правой части ─────────────────────────────────────── */
.main-wrapper {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-height: 100vh;
  overflow: hidden;
}

.main-content {
  flex: 1;
  overflow-y: auto;
  padding: 32px 36px;
}

/* ─── Подвал ────────────────────────────────────────────────────── */
.app-footer {
  background: var(--bg-2);
  border-top: 1px solid var(--border);
  padding: 16px 36px;
  flex-shrink: 0;
}

.footer-inner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 24px;
  flex-wrap: wrap;
}

.footer-left {
  display: flex;
  flex-direction: column;
  gap: 2px;
}
.footer-title {
  font-size: 14px;
  font-weight: 700;
  color: var(--text);
}
.footer-desc {
  font-size: 11px;
  color: var(--text-muted);
  max-width: 280px;
  line-height: 1.4;
}

.footer-center {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 2px;
}
.footer-label {
  font-size: 11px;
  color: var(--text-muted);
}
.footer-email {
  font-size: 12px;
  color: var(--accent);
  text-decoration: none;
  font-weight: 500;
}
.footer-email:hover {
  text-decoration: underline;
}

.footer-right {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 2px;
}
.footer-copy {
  font-size: 12px;
  font-weight: 600;
  color: var(--text);
}
.footer-uni {
  font-size: 11px;
  color: var(--text-muted);
}

/* ─── Подвал сайдбара (кнопка темы) ────────────────────────────── */
.sidebar-footer {
  margin-top: auto;
  padding: 12px 16px;
  border-top: 1px solid var(--border);
}

.theme-toggle {
  display: flex;
  align-items: center;
  gap: 10px;
  width: 100%;
  padding: 8px 10px;
  border-radius: var(--radius);
  background: transparent;
  border: 1px solid var(--border);
  color: var(--text-muted);
  cursor: pointer;
  font-size: 13px;
  transition: background .15s, color .15s;
}
.theme-toggle:hover {
  background: var(--bg-3);
  color: var(--text);
}
.theme-icon { font-size: 16px; line-height: 1; }
.theme-label { font-size: 13px; }

/* ─── Сайдбар ───────────────────────────────────────────────────── */
.sidebar-header {
  padding: 0 16px 16px;
  border-bottom: 1px solid var(--border);
  margin-bottom: 12px;
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 8px;
}

.sidebar-name {
  font-size: 14px;
  font-weight: 700;
  color: var(--text);
  line-height: 1.2;
}

/* Переопределяем глобальный .badge для сайдбара */
.sidebar-header :deep(.badge) {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 3px 10px;
  border-radius: 20px;
  font-size: 11px;
  font-weight: 600;
  line-height: 1;
}
</style>
