<template>
  <div>
    <div class="page-header">
      <h2 class="page-title">Пользователи</h2>
      <button class="btn btn-outline" @click="openCreate">+ Добавить</button>
    </div>

    <!-- Строка поиска + фильтр -->
    <div class="toolbar">
      <input v-model="search" class="search-input" style="margin:0;max-width:none;flex:1" placeholder="Поиск по имени или email..." />

      <div class="filter-wrap" @click.stop>
        <button class="btn btn-outline filter-btn" @click="filterOpen = !filterOpen">
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <polygon points="22 3 2 3 10 12.46 10 19 14 21 14 12.46 22 3"/>
          </svg>
          {{ activeRoleFilter ? roleLabel(activeRoleFilter) : 'Все роли' }}
        </button>
        <div v-if="filterOpen" class="filter-dropdown">
          <button
            v-for="opt in roleOptions"
            :key="String(opt.value)"
            :class="['filter-option', activeRoleFilter === opt.value && 'active']"
            @click="setFilter(opt.value)"
          >{{ opt.label }}</button>
        </div>
      </div>
    </div>

    <div class="table-wrap" style="margin-top:12px">
      <table>
        <thead>
          <tr>
            <th @click="toggleSort('name')" class="sortable">Имя <span class="sort-icon">{{ sortIcon('name') }}</span></th>
            <th>Email</th>
            <th @click="toggleSort('role')" class="sortable">Роль <span class="sort-icon">{{ sortIcon('role') }}</span></th>
            <th>Действия</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="u in displayed" :key="u.id">
            <td>{{ u.full_name }}</td>
            <td>{{ u.email }}</td>
            <td><span :class="['badge', roleBadge(u.role)]">{{ roleLabel(u.role) }}</span></td>
            <td>
              <button class="btn-link" @click="openEdit(u)">Изменить</button>
              <button class="btn-link danger" @click="confirmDelete(u)">Удалить</button>
            </td>
          </tr>
          <tr v-if="displayed.length === 0">
            <td colspan="4" style="text-align:center;color:var(--text-muted);padding:24px">Пользователи не найдены</td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- Модалка создания/редактирования -->
    <div v-if="modal" class="modal-overlay" @click.self="modal = null">
      <div class="modal">
        <h3 class="modal-title">{{ modal.id ? 'Редактировать пользователя' : 'Новый пользователь' }}</h3>
        <div class="form-row">
          <div class="form-group">
            <label>Фамилия</label>
            <input v-model="modal.lastName" placeholder="Иванов" />
          </div>
          <div class="form-group">
            <label>Имя</label>
            <input v-model="modal.firstName" placeholder="Иван" />
          </div>
          <div class="form-group">
            <label>Отчество</label>
            <input v-model="modal.patronymic" placeholder="Иванович" />
          </div>
        </div>
        <div class="form-group">
          <label>Email</label>
          <input v-model="modal.email" type="email" placeholder="user@uni.ru" />
        </div>
        <div class="form-group">
          <label>{{ modal.id ? 'Новый пароль (оставьте пустым, чтобы не менять)' : 'Пароль' }}</label>
          <input v-model="modal.password" type="password" placeholder="••••••••" />
        </div>
        <div class="form-group">
          <label>Роль</label>
          <select v-model="modal.role">
            <option value="admin">Администратор</option>
            <option value="teacher">Преподаватель</option>
            <option value="student">Студент</option>
          </select>
        </div>
        <div v-if="modal.role === 'student'" class="form-group">
          <label>Учебная группа</label>
          <select v-model="modal.group_id">
            <option :value="null">— не назначена —</option>
            <option v-for="g in allGroups" :key="g.id" :value="g.id">{{ g.name }}</option>
          </select>
        </div>
        <p v-if="modalError" class="error-msg">{{ modalError }}</p>
        <div class="form-actions">
          <button class="btn btn-outline" @click="modal = null">Отмена</button>
          <button class="btn btn-primary" @click="saveUser">Сохранить</button>
        </div>
      </div>
    </div>

    <!-- Подтверждение удаления -->
    <div v-if="deleteTarget" class="modal-overlay" @click.self="deleteTarget = null">
      <div class="modal">
        <h3 class="modal-title">Удалить пользователя?</h3>
        <p>{{ deleteTarget.full_name }} будет удалён без возможности восстановления.</p>
        <div class="form-actions">
          <button class="btn btn-outline" @click="deleteTarget = null">Отмена</button>
          <button class="btn btn-danger" @click="doDelete">Удалить</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { usersApi, groupsApi } from '@/api'

const users = ref([])
const allGroups = ref([])
const search = ref('')
const sortField = ref(null)
const sortDir = ref('asc')
const activeRoleFilter = ref(null)
const filterOpen = ref(false)
const modal = ref(null)
const modalError = ref('')
const deleteTarget = ref(null)

const roleOrder = { admin: 0, teacher: 1, student: 2 }

const roleOptions = [
  { value: null,      label: 'Все роли' },
  { value: 'admin',   label: 'Администратор' },
  { value: 'teacher', label: 'Преподаватель' },
  { value: 'student', label: 'Студент' },
]

const displayed = computed(() => {
  let list = [...users.value]
  if (search.value) {
    const s = search.value.toLowerCase()
    list = list.filter(u => u.full_name.toLowerCase().includes(s) || u.email.toLowerCase().includes(s))
  }
  if (activeRoleFilter.value) {
    list = list.filter(u => u.role === activeRoleFilter.value)
  }
  if (sortField.value === 'name') {
    list.sort((a, b) => {
      const cmp = a.full_name.localeCompare(b.full_name, 'ru')
      return sortDir.value === 'asc' ? cmp : -cmp
    })
  } else if (sortField.value === 'role') {
    list.sort((a, b) => {
      const cmp = roleOrder[a.role] - roleOrder[b.role]
      return sortDir.value === 'asc' ? cmp : -cmp
    })
  }
  return list
})

function toggleSort(field) {
  if (sortField.value === field) sortDir.value = sortDir.value === 'asc' ? 'desc' : 'asc'
  else { sortField.value = field; sortDir.value = 'asc' }
}
function sortIcon(field) {
  if (sortField.value !== field) return '↕'
  return sortDir.value === 'asc' ? '↑' : '↓'
}
function setFilter(value) {
  activeRoleFilter.value = value
  filterOpen.value = false
}

function handleClickOutside() { filterOpen.value = false }
onMounted(() => { load(); document.addEventListener('click', handleClickOutside) })
onUnmounted(() => document.removeEventListener('click', handleClickOutside))

async function load() {
  const [usersRes, groupsRes] = await Promise.all([usersApi.list(), groupsApi.list()])
  users.value = usersRes.data
  allGroups.value = groupsRes.data
}

function splitName(full) {
  const parts = (full || '').trim().split(/\s+/)
  return { lastName: parts[0] || '', firstName: parts[1] || '', patronymic: parts[2] || '' }
}

function openCreate() {
  modal.value = { lastName: '', firstName: '', patronymic: '', email: '', password: '', role: 'student', group_id: null }
  modalError.value = ''
}

async function openEdit(u) {
  const n = splitName(u.full_name)
  modal.value = { id: u.id, ...n, email: u.email, password: '', role: u.role, group_id: null }
  modalError.value = ''
  if (u.role === 'student') {
    try {
      const { data } = await usersApi.getGroup(u.id)
      modal.value.group_id = data?.id ?? null
    } catch {
      modal.value.group_id = null
    }
  }
}

async function saveUser() {
  modalError.value = ''
  const full_name = [modal.value.lastName, modal.value.firstName, modal.value.patronymic].filter(Boolean).join(' ')
  try {
    if (modal.value.id) {
      const payload = { full_name, email: modal.value.email }
      if (modal.value.password) payload.password = modal.value.password
      await usersApi.update(modal.value.id, payload)
      await usersApi.updateRole(modal.value.id, modal.value.role)

      // Обновляем группу студента
      if (modal.value.role === 'student') {
        // Узнаём текущую группу
        let currentGroupId = null
        try {
          const { data } = await usersApi.getGroup(modal.value.id)
          currentGroupId = data?.id ?? null
        } catch { /* ignore */ }

        if (currentGroupId !== modal.value.group_id) {
          if (currentGroupId) {
            await groupsApi.removeStudent(currentGroupId, modal.value.id)
          }
          if (modal.value.group_id) {
            await groupsApi.addStudent(modal.value.group_id, modal.value.id)
          }
        }
      }
    } else {
      const { data: created } = await usersApi.create({ full_name, email: modal.value.email, password: modal.value.password, role: modal.value.role })
      if (modal.value.role === 'student' && modal.value.group_id) {
        await groupsApi.addStudent(modal.value.group_id, created.id)
      }
    }
    modal.value = null
    load()
  } catch (e) {
    modalError.value = e.response?.data?.detail || 'Ошибка сохранения'
  }
}

function confirmDelete(u) { deleteTarget.value = u }
async function doDelete() {
  await usersApi.delete(deleteTarget.value.id)
  deleteTarget.value = null
  load()
}

function roleLabel(role) {
  return { admin: 'Администратор', teacher: 'Преподаватель', student: 'Студент' }[role] || role
}
function roleBadge(role) {
  return { admin: 'badge-admin', teacher: 'badge-teacher', student: 'badge-student' }[role] || ''
}
</script>

<style scoped>
.toolbar { display:flex;gap:10px;align-items:center; }

.filter-wrap { position:relative; }
.filter-btn { white-space:nowrap;display:flex;align-items:center;gap:6px; }

.filter-dropdown {
  position:absolute;top:calc(100% + 6px);right:0;
  background:var(--bg-2);border:1px solid var(--border);
  border-radius:var(--radius);box-shadow:0 4px 16px rgba(0,0,0,0.08);
  z-index:100;min-width:160px;overflow:hidden;
}
.filter-option { display:block;width:100%;text-align:left;padding:10px 16px;font-size:14px;cursor:pointer;background:none;border:none;color:var(--text); }
.filter-option:hover { background:var(--bg-3); }
.filter-option.active { color:var(--accent);font-weight:600; }

.sortable { cursor:pointer;user-select:none; }
.sortable:hover { color:var(--accent); }
.sort-icon { margin-left:4px;font-size:11px;color:var(--text-muted); }

.form-row { display:flex;gap:10px;margin-bottom:0; }
.form-row .form-group { flex:1; }

.btn-link { background:none;border:none;color:var(--accent);cursor:pointer;font-size:13px;padding:0;margin-right:12px; }
.btn-link.danger { color:var(--danger); }
.error-msg { color:var(--danger);font-size:13px;margin-bottom:8px; }
</style>
