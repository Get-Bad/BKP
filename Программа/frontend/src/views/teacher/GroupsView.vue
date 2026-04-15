<template>
  <div>
    <div class="page-header">
      <h2 class="page-title">Учебные группы</h2>
    </div>

    <div class="table-wrap">
      <table>
        <thead>
          <tr>
            <th>Название</th>
            <th>Курс</th>
            <th>Дисциплины</th>
            <th>Студентов</th>
            <th>Действия</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="g in groups" :key="g.id">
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
              <span class="count-badge">{{ g.student_count ?? '—' }}</span>
            </td>
            <td>
              <button class="btn-link" @click="openMembers(g)">Состав</button>
            </td>
          </tr>
          <tr v-if="groups.length === 0">
            <td colspan="5" style="text-align:center;color:var(--text-muted);padding:24px">Нет групп</td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- Состав группы -->
    <div v-if="membersGroup" class="modal-overlay" @click.self="membersGroup = null">
      <div class="modal members-modal">
        <div class="members-modal-header">
          <h3 class="modal-title" style="margin-bottom:0">Состав группы «{{ membersGroup.name }}»</h3>
          <div v-if="membersGroup.disciplines.length > 0" class="chips" style="margin-top:10px">
            <span v-for="d in membersGroup.disciplines" :key="d.id" class="chip">{{ d.name }}</span>
          </div>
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
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { groupsApi } from '@/api'

const groups = ref([])
const membersGroup = ref(null)
const membersList = ref([])
const membersLoading = ref(false)

async function load() {
  const { data } = await groupsApi.my()
  groups.value = data
  await Promise.all(data.map(async (g) => {
    try {
      const { data: students } = await groupsApi.students(g.id)
      g.student_count = students.length
    } catch {
      g.student_count = 0
    }
  }))
}

onMounted(load)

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
</script>

<style scoped>
.chips { display:flex;flex-wrap:wrap;gap:5px; }
.chip {
  display:inline-block;background:var(--bg-3);border:1px solid var(--border);
  border-radius:20px;padding:2px 10px;font-size:12px;color:var(--text-muted);white-space:nowrap;
}
.course-badge {
  display:inline-block;background:var(--bg-3);border:1px solid var(--border);
  border-radius:20px;padding:2px 10px;font-size:12px;font-weight:600;color:var(--text-muted);
}
.count-badge {
  display:inline-flex;align-items:center;justify-content:center;
  background:var(--bg-3);border:1px solid var(--border);
  border-radius:20px;padding:2px 10px;font-size:12px;font-weight:600;color:var(--text-muted);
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

.btn-link { background:none;border:none;color:var(--accent);cursor:pointer;font-size:13px;padding:0;margin-right:12px; }
</style>
