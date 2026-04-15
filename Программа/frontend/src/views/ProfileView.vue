<template>
  <div>
    <div class="page-header">
      <h2 class="page-title">Профиль</h2>
    </div>

    <!-- Карточка пользователя -->
    <div class="profile-card">
      <div class="avatar">{{ initials }}</div>
      <div class="profile-info">
        <div class="profile-name">{{ auth.user?.full_name }}</div>
        <div class="profile-email">{{ auth.user?.email }}</div>
        <span :class="['badge', roleBadge]">{{ roleLabel }}</span>
      </div>
    </div>

    <!-- Форма редактирования -->
    <div class="profile-form">
      <h3>Изменить данные</h3>
      <div class="form-row">
        <div class="form-group">
          <label>Фамилия</label>
          <input v-model="form.lastName" placeholder="Иванов" />
        </div>
        <div class="form-group">
          <label>Имя</label>
          <input v-model="form.firstName" placeholder="Иван" />
        </div>
        <div class="form-group">
          <label>Отчество</label>
          <input v-model="form.patronymic" placeholder="Иванович" />
        </div>
      </div>
      <div class="form-group">
        <label>Email</label>
        <input v-model="form.email" type="email" />
      </div>

      <p v-if="saveSuccess" class="success-msg">Данные обновлены</p>
      <p v-if="saveError" class="error-msg">{{ saveError }}</p>

      <div class="form-actions-row">
        <button class="btn btn-primary" @click="save">Сохранить</button>
        <button class="btn btn-outline" @click="showPasswordModal = true">Изменить пароль</button>
        <button class="btn btn-outline danger-btn" @click="showLogoutConfirm = true">Выйти из системы</button>
      </div>
    </div>

    <!-- Модалка смены пароля -->
    <div v-if="showPasswordModal" class="modal-overlay" @click.self="closePasswordModal">
      <div class="modal">
        <h3 class="modal-title">Изменить пароль</h3>
        <div class="form-group">
          <label>Текущий пароль</label>
          <input v-model="pwdForm.old" type="password" placeholder="••••••••" />
        </div>
        <div class="form-group">
          <label>Новый пароль</label>
          <input v-model="pwdForm.newPwd" type="password" placeholder="••••••••" />
        </div>
        <div class="form-group">
          <label>Повторите новый пароль</label>
          <input v-model="pwdForm.confirm" type="password" placeholder="••••••••" />
        </div>
        <p v-if="pwdError" class="error-msg">{{ pwdError }}</p>
        <p v-if="pwdSuccess" class="success-msg">Пароль успешно изменён</p>
        <div class="form-actions">
          <button class="btn btn-outline" @click="closePasswordModal">Отмена</button>
          <button class="btn btn-primary" @click="changePassword">Подтвердить</button>
        </div>
      </div>
    </div>

    <!-- Подтверждение выхода -->
    <div v-if="showLogoutConfirm" class="modal-overlay" @click.self="showLogoutConfirm = false">
      <div class="modal" style="max-width:400px;text-align:center">
        <div class="logout-icon">👋</div>
        <h3 class="modal-title" style="justify-content:center">Выйти из системы?</h3>
        <p style="color:var(--text-muted);font-size:14px;margin-bottom:24px">
          Вы будете перенаправлены на страницу входа.
        </p>
        <div class="form-actions" style="justify-content:center">
          <button class="btn btn-outline" @click="showLogoutConfirm = false">Отмена</button>
          <button class="btn btn-danger" @click="handleLogout">Выйти</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { usersApi } from '@/api'
import api from '@/api'

const auth = useAuthStore()
const router = useRouter()

// Разбиваем full_name на части при открытии
function splitName(full) {
  const parts = (full || '').trim().split(/\s+/)
  return {
    lastName:   parts[0] || '',
    firstName:  parts[1] || '',
    patronymic: parts[2] || '',
  }
}

const nameParts = splitName(auth.user?.full_name)
const form = ref({
  lastName:   nameParts.lastName,
  firstName:  nameParts.firstName,
  patronymic: nameParts.patronymic,
  email:      auth.user?.email || '',
})

const saveSuccess = ref(false)
const saveError   = ref('')

const showPasswordModal = ref(false)
const pwdForm = ref({ old: '', newPwd: '', confirm: '' })
const pwdError   = ref('')
const showLogoutConfirm = ref(false)
const pwdSuccess = ref(false)

const initials = computed(() => {
  const parts = (auth.user?.full_name || '').split(' ')
  return parts.slice(0, 2).map(p => p[0]).join('').toUpperCase()
})

const roleLabel = computed(() => (
  { admin: 'Администратор', teacher: 'Преподаватель', student: 'Студент' }[auth.user?.role] || ''
))
const roleBadge = computed(() => (
  { admin: 'badge-admin', teacher: 'badge-teacher', student: 'badge-student' }[auth.user?.role] || ''
))

async function save() {
  saveSuccess.value = false
  saveError.value = ''
  const full_name = [form.value.lastName, form.value.firstName, form.value.patronymic]
    .filter(Boolean).join(' ')
  try {
    const { data } = await usersApi.updateMe({ full_name, email: form.value.email })
    auth.user = data
    localStorage.setItem('user', JSON.stringify(data))
    saveSuccess.value = true
  } catch (e) {
    saveError.value = e.response?.data?.detail || 'Ошибка сохранения'
  }
}

async function changePassword() {
  pwdError.value = ''
  pwdSuccess.value = false
  if (!pwdForm.value.old || !pwdForm.value.newPwd || !pwdForm.value.confirm) {
    pwdError.value = 'Заполните все поля'
    return
  }
  if (pwdForm.value.newPwd !== pwdForm.value.confirm) {
    pwdError.value = 'Новые пароли не совпадают'
    return
  }
  try {
    await api.post('/users/me/change-password', {
      old_password: pwdForm.value.old,
      new_password: pwdForm.value.newPwd,
    })
    pwdSuccess.value = true
    pwdForm.value = { old: '', newPwd: '', confirm: '' }
  } catch (e) {
    pwdError.value = e.response?.data?.detail || 'Ошибка смены пароля'
  }
}

function closePasswordModal() {
  showPasswordModal.value = false
  pwdError.value = ''
  pwdSuccess.value = false
  pwdForm.value = { old: '', newPwd: '', confirm: '' }
}

function handleLogout() {
  auth.logout()
  router.push('/login')
}
</script>

<style scoped>
.profile-card {
  display: flex;
  align-items: center;
  gap: 20px;
  background: var(--bg-2);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 24px;
  margin-bottom: 24px;
}

.avatar {
  width: 64px;
  height: 64px;
  border-radius: 50%;
  background: var(--accent);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 20px;
  font-weight: 700;
  color: #fff;
  flex-shrink: 0;
}

.profile-name  { font-size: 18px; font-weight: 700; margin-bottom: 4px; }
.profile-email { color: var(--text-muted); margin-bottom: 8px; }

.profile-form {
  background: var(--bg-2);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 24px;
  max-width: 680px;
}

.profile-form h3 { margin-bottom: 20px; font-size: 16px; }

.form-row {
  display: flex;
  gap: 12px;
  margin-bottom: 0;
}
.form-row .form-group { flex: 1; }

.form-actions-row {
  display: flex;
  gap: 10px;
  margin-top: 20px;
  flex-wrap: wrap;
}

.danger-btn { color: var(--danger); border-color: var(--danger); }
.danger-btn:hover { background: rgba(224,49,49,0.08); }

.logout-icon { font-size: 40px; margin-bottom: 12px; }

.success-msg { color: var(--success); font-size: 13px; margin-bottom: 8px; }
.error-msg   { color: var(--danger);  font-size: 13px; margin-bottom: 8px; }
</style>
