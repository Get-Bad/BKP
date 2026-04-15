<template>
  <div>
    <div class="page-header">
      <h2 class="page-title">Дисциплины</h2>
      <button class="btn btn-outline" @click="openCreate">+ Добавить</button>
    </div>

    <!-- Поиск + фильтр -->
    <div class="toolbar">
      <div class="search-wrap">
        <input
          v-model="search"
          class="search-input"
          placeholder="Поиск по названию..."
        />
      </div>
      <div class="filter-wrap" @click.stop>
        <button
          class="btn btn-outline filter-btn"
          :class="{ active: selectedTeacher !== null }"
          @click="filterOpen = !filterOpen"
        >
          {{ selectedTeacher ? selectedTeacherName : 'Преподаватель' }}
          <span class="filter-arrow">▾</span>
        </button>
        <div v-if="filterOpen" class="filter-dropdown">
          <div
            class="filter-item"
            :class="{ selected: selectedTeacher === null }"
            @click="selectTeacher(null)"
          >
            Все преподаватели
          </div>
          <div
            v-for="t in allTeachers"
            :key="t.id"
            class="filter-item"
            :class="{ selected: selectedTeacher === t.id }"
            @click="selectTeacher(t.id)"
          >
            {{ t.full_name }}
          </div>
        </div>
      </div>
    </div>

    <div class="table-wrap">
      <table>
        <thead>
          <tr>
            <th>
              <button class="sort-btn" @click="toggleSort">
                Название
                <span class="sort-icon">{{ sortDir === 'asc' ? '↑' : sortDir === 'desc' ? '↓' : '↕' }}</span>
              </button>
            </th>
            <th>Преподаватели</th>
            <th>Действия</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="d in filteredDisciplines" :key="d.id">
            <td>{{ d.name }}</td>
            <td>
              <div class="teachers-list">
                <span v-if="d.teachers.length === 0" style="color:var(--text-muted)">—</span>
                <span v-for="t in d.teachers" :key="t.id" class="teacher-chip">{{ t.full_name }}</span>
              </div>
            </td>
            <td>
              <button class="btn-link" @click="openEdit(d)">Изменить</button>
              <button class="btn-link danger" @click="confirmDelete(d)">Удалить</button>
            </td>
          </tr>
          <tr v-if="filteredDisciplines.length === 0">
            <td colspan="3" style="text-align:center;color:var(--text-muted);padding:24px">Нет дисциплин</td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- Модалка создания/редактирования -->
    <div v-if="modal" class="modal-overlay" @click.self="modal = null">
      <div class="modal" style="max-width:520px">
        <h3 class="modal-title">{{ modal.id ? 'Редактировать дисциплину' : 'Новая дисциплина' }}</h3>
        <div class="form-group">
          <label>Название</label>
          <input v-model="modal.name" placeholder="Программирование на Python" />
        </div>

        <div class="form-group">
          <label>Преподаватели</label>
          <div class="teachers-select">
            <label
              v-for="t in allTeachers"
              :key="t.id"
              class="teacher-checkbox"
            >
              <input
                type="checkbox"
                style="width:auto"
                :checked="modal.teacher_ids.includes(t.id)"
                @change="toggleTeacher(t.id)"
              />
              {{ t.full_name }}
            </label>
            <p v-if="allTeachers.length === 0" style="color:var(--text-muted);font-size:13px">
              Нет доступных преподавателей
            </p>
          </div>
        </div>

        <div class="form-actions">
          <button class="btn btn-outline" @click="modal = null">Отмена</button>
          <button class="btn btn-primary" @click="save">Сохранить</button>
        </div>
      </div>
    </div>

    <!-- Подтверждение удаления -->
    <div v-if="deleteTarget" class="modal-overlay" @click.self="deleteTarget = null">
      <div class="modal">
        <h3 class="modal-title">Удалить дисциплину?</h3>
        <p>«{{ deleteTarget.name }}» будет удалена без возможности восстановления.</p>
        <div class="form-actions">
          <button class="btn btn-outline" @click="deleteTarget = null">Отмена</button>
          <button class="btn btn-danger" @click="doDelete">Удалить</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { disciplinesApi, usersApi } from '@/api'

const disciplines = ref([])
const allTeachers = ref([])
const modal = ref(null)
const deleteTarget = ref(null)

// Поиск и фильтрация
const search = ref('')
const selectedTeacher = ref(null)
const filterOpen = ref(false)

// Сортировка: null → asc → desc → null
const sortDir = ref(null)

function toggleSort() {
  if (sortDir.value === null) sortDir.value = 'asc'
  else if (sortDir.value === 'asc') sortDir.value = 'desc'
  else sortDir.value = null
}

const selectedTeacherName = computed(() => {
  return allTeachers.value.find(t => t.id === selectedTeacher.value)?.full_name || ''
})

function selectTeacher(id) {
  selectedTeacher.value = id
  filterOpen.value = false
}

const filteredDisciplines = computed(() => {
  let list = disciplines.value

  if (search.value.trim()) {
    const q = search.value.trim().toLowerCase()
    list = list.filter(d => d.name.toLowerCase().includes(q))
  }

  if (selectedTeacher.value !== null) {
    list = list.filter(d => d.teachers.some(t => t.id === selectedTeacher.value))
  }

  if (sortDir.value) {
    list = [...list].sort((a, b) => {
      const cmp = a.name.localeCompare(b.name, 'ru')
      return sortDir.value === 'asc' ? cmp : -cmp
    })
  }

  return list
})

async function load() {
  const [d, u] = await Promise.all([disciplinesApi.list(), usersApi.list()])
  disciplines.value = d.data
  allTeachers.value = u.data.filter(u => u.role === 'teacher')
}

onMounted(() => {
  load()
  document.addEventListener('click', () => { filterOpen.value = false })
})

function openCreate() {
  modal.value = { name: '', teacher_ids: [] }
}

function openEdit(d) {
  modal.value = {
    id: d.id,
    name: d.name,
    teacher_ids: d.teachers.map(t => t.id),
  }
}

function toggleTeacher(id) {
  const ids = modal.value.teacher_ids
  const idx = ids.indexOf(id)
  if (idx === -1) ids.push(id)
  else ids.splice(idx, 1)
}

async function save() {
  if (modal.value.id) {
    await disciplinesApi.update(modal.value.id, {
      name: modal.value.name,
      teacher_ids: modal.value.teacher_ids,
    })
  } else {
    await disciplinesApi.create({
      name: modal.value.name,
      teacher_ids: modal.value.teacher_ids,
    })
  }
  modal.value = null
  load()
}

function confirmDelete(d) { deleteTarget.value = d }
async function doDelete() {
  await disciplinesApi.delete(deleteTarget.value.id)
  deleteTarget.value = null
  load()
}
</script>

<style scoped>
.btn-link { background:none;border:none;color:var(--accent);cursor:pointer;font-size:13px;padding:0;margin-right:12px; }
.btn-link.danger { color:var(--danger); }

.toolbar {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 16px;
}

.search-wrap { flex: 1; }
.search-input {
  width: 100%;
  padding: 8px 12px;
  border: 1px solid var(--border);
  border-radius: var(--radius);
  background: var(--bg-2);
  color: var(--text);
  font-size: 14px;
}
.search-input:focus { outline: none; border-color: var(--accent); }

.filter-wrap { position: relative; }
.filter-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  white-space: nowrap;
}
.filter-btn.active { border-color: var(--accent); color: var(--accent); }
.filter-arrow { font-size: 11px; }

.filter-dropdown {
  position: absolute;
  top: calc(100% + 6px);
  right: 0;
  min-width: 200px;
  background: var(--bg-2);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  box-shadow: 0 4px 16px rgba(0,0,0,.1);
  z-index: 100;
  overflow: hidden;
}
.filter-item {
  padding: 9px 14px;
  font-size: 13px;
  cursor: pointer;
  color: var(--text);
}
.filter-item:hover { background: var(--bg-3); }
.filter-item.selected { color: var(--accent); font-weight: 600; }

.sort-btn {
  background: none;
  border: none;
  cursor: pointer;
  font-size: 13px;
  font-weight: 600;
  color: inherit;
  padding: 0;
  display: flex;
  align-items: center;
  gap: 4px;
  white-space: nowrap;
}
.sort-icon { font-size: 12px; color: var(--accent); }

.teachers-list {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}
.teacher-chip {
  display: inline-block;
  background: var(--bg-3);
  border: 1px solid var(--border);
  border-radius: 20px;
  padding: 2px 10px;
  font-size: 12px;
}

.teachers-select {
  display: flex;
  flex-direction: column;
  gap: 8px;
  max-height: 200px;
  overflow-y: auto;
  background: var(--bg-3);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 10px 12px;
}
.teacher-checkbox {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
  cursor: pointer;
  user-select: none;
}
</style>
