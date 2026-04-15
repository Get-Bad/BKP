<template>
  <div>
    <div class="page-header">
      <div>
        <h2 class="page-title">Успеваемость – {{ currentGroup?.name || '—' }}</h2>
      </div>
      <select v-model="selectedGroupId" style="width:200px">
        <option :value="null">Выберите группу</option>
        <option v-for="g in groups" :key="g.id" :value="g.id">{{ g.name }}</option>
      </select>
    </div>

    <div v-if="selectedGroupId" class="table-wrap" style="overflow-x:auto">
      <table>
        <thead>
          <tr>
            <th>Студент</th>
            <th v-for="a in assignments" :key="a.id" style="white-space:nowrap;text-align:center">{{ shortTitle(a.title) }}</th>
            <th style="text-align:center">Средняя</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="s in students" :key="s.id">
            <td>{{ s.full_name }}</td>
            <td v-for="a in assignments" :key="a.id" style="text-align:center">
              <span
                v-if="gradeFor(s.id, a.id)"
                :class="['grade-badge', `grade-${gradeFor(s.id, a.id)}`]"
                style="cursor:pointer"
                @click="openGrade(s, a)"
              >{{ gradeFor(s.id, a.id) }}</span>
              <span
                v-else
                class="grade-badge grade-empty"
                style="cursor:pointer"
                @click="openGrade(s, a)"
              >–</span>
            </td>
            <td style="text-align:center;font-weight:700">{{ avg(s.id) }}</td>
          </tr>
          <tr v-if="students.length === 0">
            <td :colspan="assignments.length + 2" style="text-align:center;color:var(--text-muted);padding:24px">
              Студенты не найдены
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <div v-else class="empty-state">Выберите группу для просмотра успеваемости</div>

    <!-- Модалка оценки -->
    <div v-if="gradeModal" class="modal-overlay" @click.self="gradeModal = null">
      <div class="modal">
        <h3 class="modal-title">Оценка: {{ gradeModal.student.full_name }}</h3>
        <p class="text-muted" style="margin-bottom:16px">{{ gradeModal.assignment.title }}</p>
        <div class="form-group">
          <label>Оценка (1–5)</label>
          <select v-model="gradeModal.grade">
            <option :value="null">— не выставлена —</option>
            <option v-for="n in [5,4,3,2,1]" :key="n" :value="n">{{ n }}</option>
          </select>
        </div>
        <div class="form-group">
          <label>Комментарий</label>
          <textarea v-model="gradeModal.comment" rows="2" style="resize:vertical"></textarea>
        </div>
        <div class="form-actions">
          <button v-if="gradeModal.existingId" class="btn btn-danger" style="margin-right:auto" @click="deleteGrade">Удалить</button>
          <button class="btn btn-outline" @click="gradeModal = null">Отмена</button>
          <button class="btn btn-primary" @click="saveGrade">Сохранить</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import { groupsApi, assignmentsApi, gradesApi } from '@/api'

const groups = ref([])
const students = ref([])
const assignments = ref([])
const gradesMap = ref({}) // { student_id: { assignment_id: { id, grade, comment } } }
const selectedGroupId = ref(null)
const gradeModal = ref(null)

const currentGroup = computed(() => groups.value.find(g => g.id === selectedGroupId.value))

onMounted(async () => {
  const { data } = await groupsApi.my()
  groups.value = data
})

watch(selectedGroupId, async (gid) => {
  if (!gid) return
  const [s, a] = await Promise.all([groupsApi.students(gid), assignmentsApi.list({ group_id: gid })])
  students.value = s.data
  assignments.value = a.data

  const map = {}
  for (const assignment of a.data) {
    const { data: grades } = await gradesApi.list(assignment.id)
    for (const g of grades) {
      if (!map[g.student_id]) map[g.student_id] = {}
      map[g.student_id][assignment.id] = { id: g.id, grade: g.grade, comment: g.comment }
    }
  }
  gradesMap.value = map
})

function gradeFor(sid, aid) {
  return gradesMap.value[sid]?.[aid]?.grade || null
}

function avg(sid) {
  const vals = assignments.value.map(a => gradesMap.value[sid]?.[a.id]?.grade).filter(Boolean)
  if (!vals.length) return '—'
  return (vals.reduce((a, b) => a + b, 0) / vals.length).toFixed(1)
}

function shortTitle(t) {
  return t.length > 12 ? t.slice(0, 10) + '…' : t
}

function openGrade(student, assignment) {
  const existing = gradesMap.value[student.id]?.[assignment.id]
  gradeModal.value = {
    student,
    assignment,
    grade: existing?.grade || null,
    comment: existing?.comment || '',
    existingId: existing?.id || null,
  }
}

async function saveGrade() {
  const { student, assignment, grade, comment, existingId } = gradeModal.value
  if (!grade) return
  if (existingId) {
    await gradesApi.update(assignment.id, existingId, { grade, comment })
  } else {
    await gradesApi.create(assignment.id, { student_id: student.id, grade, comment })
  }
  gradeModal.value = null
  // Перезагружаем оценки
  const { data: grades } = await gradesApi.list(assignment.id)
  for (const g of grades) {
    if (!gradesMap.value[g.student_id]) gradesMap.value[g.student_id] = {}
    gradesMap.value[g.student_id][assignment.id] = { id: g.id, grade: g.grade, comment: g.comment }
  }
}

async function deleteGrade() {
  const { assignment, existingId } = gradeModal.value
  await gradesApi.delete(assignment.id, existingId)
  gradeModal.value = null
  const { data: grades } = await gradesApi.list(assignment.id)
  for (const sid of Object.keys(gradesMap.value)) {
    delete gradesMap.value[sid]?.[assignment.id]
  }
  for (const g of grades) {
    if (!gradesMap.value[g.student_id]) gradesMap.value[g.student_id] = {}
    gradesMap.value[g.student_id][assignment.id] = { id: g.id, grade: g.grade, comment: g.comment }
  }
}
</script>

<style scoped>
.empty-state { text-align:center;color:var(--text-muted);padding:60px 0;font-size:15px; }
</style>
