<template>
  <div class="login-page">
    <div class="login-box">
      <div class="login-icon">
        <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <rect x="3" y="11" width="18" height="11" rx="2"/>
          <path d="M7 11V7a5 5 0 0 1 10 0v4"/>
        </svg>
      </div>
      <h1>Вход в систему</h1>
      <p class="subtitle">Система управления образовательными процессами</p>

      <form @submit.prevent="handleLogin">
        <div class="form-group">
          <label>Email</label>
          <input v-model="email" type="email" placeholder="example@university.ru" required />
        </div>
        <div class="form-group">
          <label>Пароль</label>
          <input v-model="password" type="password" placeholder="••••••••" required />
        </div>
        <p v-if="error" class="error-msg">{{ error }}</p>
        <button type="submit" class="btn btn-primary login-btn" :disabled="loading">
          {{ loading ? 'Вход...' : 'Войти' }}
        </button>
      </form>

      <p class="hint">При возникновении проблем со входом обратитесь к администратору</p>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const router = useRouter()
const auth = useAuthStore()

const email = ref('')
const password = ref('')
const error = ref('')
const loading = ref(false)

async function handleLogin() {
  error.value = ''
  loading.value = true
  try {
    await auth.login(email.value, password.value)
    if (auth.isAdmin) router.push('/admin')
    else if (auth.isTeacher) router.push('/teacher')
    else router.push('/student')
  } catch (e) {
    error.value = e.response?.data?.detail || 'Ошибка входа'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--bg);
}

.login-box {
  width: 100%;
  max-width: 440px;
  text-align: center;
  padding: 20px;
}

.login-icon {
  width: 64px;
  height: 64px;
  background: var(--bg-3);
  border: 1px solid var(--border);
  border-radius: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 20px;
  color: var(--accent);
}

h1 { font-size: 24px; font-weight: 700; margin-bottom: 6px; }

.subtitle { color: var(--text-muted); margin-bottom: 32px; }

.login-box form {
  background: var(--bg-2);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 28px;
  text-align: left;
}

.login-btn { width: 100%; justify-content: center; padding: 12px; font-size: 15px; }

.error-msg { color: var(--danger); font-size: 13px; margin-bottom: 12px; }

.hint { margin-top: 20px; font-size: 13px; color: var(--text-muted); }
</style>
