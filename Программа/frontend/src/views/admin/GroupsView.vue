<template>
  <div>
    <div class="page-header">
      <h2 class="page-title">Учебные группы</h2>
      <button class="btn btn-outline" @click="openCreate">+ Добавить</button>
    </div>

    <div class="table-wrap">
      <table>
        <thead>
          <tr>
            <th>Название</th>
            <th>
              <button class="sort-btn" @click="toggleSort">
                Курс
                <span class="sort-icon">{{ sortDir === 'asc' ? '↑' : sortDir === 'desc' ? '↓' : '↕' }}</span>
              </button>
            </th>
            <th>Дисциплины</th>
            <th>Действия</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="g in sortedGroups" :key="g.id">
            <td>{{ g.name }}</td>
            <td>
              <span v-if="g.course" class="course-badge">{{ g.course }} курс</span>
              <span v-else style="color:var(--text-muted)">—</span>
            </td>
            <td>
              <div class="chips">
                <span v-if="g.disciplines.length === 0" style="color:var(--text-muted)">—</span>
                <span v-for="d in g.disciplines" :key="d.id" class="chip">{{ d.name }}</span>
              </div>
            </td>
            <td>
              <button class="btn-link" @click="openMembers(g)">Состав</button>
              <button class="btn-link" @click="openEdit(g)">Изменить</button>
              <button class="btn-link danger" @click="confirmDelete(g)">Удалить</button>
            </td>
          </tr>
          <tr v-if="groups.length === 0">
            <td colspan="4" style="text-align:center;color:var(--text-muted);padding:24px">Нет групп</td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- Модалка создания/редактирования -->
    <div v-if="modal" class="modal-overlay" @click.self="modal = null">
      <div class="modal" style="max-width:520px">
        <h3 class="modal-title">{{ modal.id ? 'Редактировать группу' : 'Новая группа' }}</h3>

        <div class="form-group">
          <label>Название</label>
          <input v-model="modal.name" placeholder="БСТ2202" />
        </div>

        <div class="form-group">
          <label>Курс</label>
          <select v-model="modal.course">
            <option :value="null">— не указан —</option>
            <option v-for="n in 6" :key="n" :value="n">{{ n }} курс</option>
          </select>
        </div>

        <div class="form-group">
          <label>Дисциплины</label>
          <div class="multi-select">
            <label
              v-for="d in allDisciplines"
              :key="d.id"
              class="multi-select-item"
            >
              <input
                type="checkbox"
                style="width:auto"
                :checked="modal.discipline_ids.includes(d.id)"
                @change="toggleDiscipline(d.id)"
              />
              {{ d.name }}
            </label>
            <p v-if="allDisciplines.length === 0" style="color:var(--text-muted);font-size:13px">
              Нет доступных дисциплин
            </p>
          </div>
        </div>

        <div class="form-actions">
          <button class="btn btn-outline" @click="modal = null">Отмена</button>
          <button class="btn btn-primary" @click="saveGroup">Сохранить</button>
        </div>
      </div>
    </div>

    <!-- Состав группы -->
    <div v-if="membersGroup" class="modal-overlay" @click.self="membersGroup = null">
      <div class="modal members-modal">
        <div class="members-modal-header">
          <h3 class="modal-title" style="margin-bottom:0">Состав группы «{{ membersGroup.name }}»</h3>
        </div>
        <div class="members-modal-body">
          <div v-if="membersLoading" style="color:var(--text-muted);text-align:center;padding:24px">Загрузка...</div>
          <div v-else-if="membersList.length === 0" style="color:var(--text-muted);font-size:14px;padding:8px 0">
            В группе нет студентов
          </div>
          <ul v-else class="members-list">
            <li v-for="(s, idx) in membersList" :key="s.id" class="member-item">
              <span class="member-num">{{ idx + 1 }}</span>
              <span class="member-name">{{ s.full_name }}</span>
              <span class="member-email">{{ s.email }}</span>
            </li>
          </ul>
        </div>
        <div class="members-modal-footer">
          <button class="btn btn-outline" @click="membersGroup = null">Закрыть</button>
        </div>
      </div>
    </div>

    <!-- Удаление -->
    <div v-if="deleteTarget" class="modal-overlay" @click.self="deleteTarget = null">
      <div class="modal">
        <h3 class="modal-title">Удалить группу?</h3>
        <p>Группа «{{ deleteTarget.name }}» будет удалена.</p>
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
import { groupsApi, disciplinesApi } from '@/api'

const groups = ref([])
const allDisciplines = ref([])
const modal = ref(null)
const deleteTarget = ref(null)
const membersGroup = ref(null)
const membersList = ref([])
const membersLoading = ref(false)

// Сортировка по курсу: null → asc → desc → null
const sortDir = ref(null)

function toggleSort() {
  if (sortDir.value === null) sortDir.value = 'asc'
  else if (sortDir.value === 'asc') sortDir.value = 'desc'
  else sortDir.value = null
}

const sortedGroups = computed(() => {
  if (!sortDir.value) return groups.value
  return [...groups.value].sort((a, b) => {
    const ca = a.course ?? 0
    const cb = b.course ?? 0
    return sortDir.value === 'asc' ? ca - cb : cb - ca
  })
})

async function load() {
  const [g, d] = await Promise.all([groupsApi.list(), disciplinesApi.list()])
  groups.value = g.data
  allDisciplines.value = d.data
}

onMounted(load)

function openCreate() {
  modal.value = { name: '', course: null, discipline_ids: [] }
}

function openEdit(g) {
  modal.value = {
    id: g.id,
    name: g.name,
    course: g.course,
    discipline_ids: g.disciplines.map(d => d.id),
  }
}

function toggleDiscipline(id) {
  const ids = modal.value.discipline_ids
  const idx = ids.indexOf(id)
  if (idx === -1) ids.push(id)
  else {
    ids.splice(idx, 1)
  }
}

async function saveGroup() {
  const payload = {
    name: modal.value.name,
    course: modal.value.course,
    discipline_ids: modal.value.discipline_ids,
  }
  if (modal.value.id) {
    await groupsApi.update(modal.value.id, payload)
  } else {
    await groupsApi.create(payload)
  }
  modal.value = null
  load()
}

async function openMembers(g) {
  membersGroup.value = g
  membersList.value = []
  membersLoading.value = true
  try {
    const { data } = await groupsApi.students(g.id)
    membersList.value = data
  } finally {
    membersLoading.value = false
  }
}

function confirmDelete(g) { deleteTarget.value = g }
async function doDelete() {
  await groupsApi.delete(deleteTarget.value.id)
  deleteTarget.value = null
  load()
}
</script>

<style scoped>
.btn-link { background:none;border:none;color:var(--accent);cursor:pointer;font-size:13px;padding:0;margin-right:12px; }
.btn-link.danger { color:var(--danger); }
.hint-msg { color:var(--warning);font-size:12px;margin-top:4px; }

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

.course-badge {
  display: inline-block;
  background: var(--bg-3);
  border: 1px solid var(--border);
  border-radius: 20px;
  padding: 2px 10px;
  font-size: 12px;
  font-weight: 600;
  color: var(--text-muted);
  white-space: nowrap;
}

.chips { display:flex;flex-wrap:wrap;gap:5px; }
.chip {
  display:inline-block;background:var(--bg-3);border:1px solid var(--border);
  border-radius:20px;padding:2px 10px;font-size:12px;color:var(--text-muted);
  white-space:nowrap;
}

.multi-select {
  display:flex;flex-direction:column;gap:8px;
  max-height:180px;overflow-y:auto;
  background:var(--bg-3);border:1px solid var(--border);
  border-radius:var(--radius);padding:10px 12px;
}
.multi-select-item {
  display:flex;align-items:center;gap:8px;
  font-size:14px;cursor:pointer;user-select:none;
}

.members-modal {
  max-width: 520px;
  width: 100%;
  max-height: 82vh;
  display: flex;
  flex-direction: column;
  padding: 0;
  overflow: hidden;
}
.members-modal-header {
  padding: 24px 24px 16px;
  border-bottom: 1px solid var(--border);
  flex-shrink: 0;
}
.members-modal-body {
  flex: 1;
  overflow-y: auto;
  padding: 16px 24px;
}
.members-modal-footer {
  padding: 14px 24px;
  border-top: 1px solid var(--border);
  display: flex;
  justify-content: flex-end;
  flex-shrink: 0;
}

.members-list { list-style:none;padding:0;margin:0;display:flex;flex-direction:column;gap:8px; }
.member-item { display:flex;align-items:center;gap:10px;padding:8px 12px;background:var(--bg-3);border-radius:var(--radius);border:1px solid var(--border); }
.member-num { font-size:12px;color:var(--text-muted);min-width:20px;text-align:right; }
.member-name { font-size:14px;font-weight:500;color:var(--text);flex:1; }
.member-email { font-size:12px;color:var(--text-muted); }
</style>
