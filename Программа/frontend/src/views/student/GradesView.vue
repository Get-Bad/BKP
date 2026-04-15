<template>
  <div>
    <div class="page-header">
      <h2 class="page-title">Моя успеваемость</h2>
    </div>

    <div class="table-wrap">
      <table>
        <thead>
          <tr>
            <th>Задание</th>
            <th>Дисциплина</th>
            <th style="text-align:center">Оценка</th>
            <th>Комментарий</th>
            <th>Дата</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="g in grades" :key="g.id">
            <td>{{ assignmentTitle(g.assignment_id) }}</td>
            <td>{{ disciplineTitle(g.assignment_id) }}</td>
            <td style="text-align:center">
              <span :class="['grade-badge', `grade-${g.grade}`]">{{ g.grade }}</span>
            </td>
            <td style="color:var(--text-muted)">{{ g.comment || '—' }}</td>
            <td style="color:var(--text-muted)">{{ formatDate(g.created_at) }}</td>
          </tr>
          <tr v-if="grades.length === 0">
            <td colspan="5" style="text-align:center;color:var(--text-muted);padding:24px">Оценок пока нет</td>
          </tr>
        </tbody>
      </table>
    </div>

    <div v-if="grades.length" class="avg-block">
      Средняя оценка: <strong>{{ avgGrade }}</strong>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { usersApi, assignmentsApi } from '@/api'

const grades = ref([])
const assignments = ref([])

onMounted(async () => {
  const [g, a] = await Promise.all([usersApi.myGrades(), assignmentsApi.list()])
  grades.value = g.data
  assignments.value = a.data
})

function assignmentTitle(aid) {
  return assignments.value.find(a => a.id === aid)?.title || `#${aid}`
}

function disciplineTitle(aid) {
  const a = assignments.value.find(a => a.id === aid)
  return a?.discipline_id ? `Дисциплина #${a.discipline_id}` : '—'
}

function formatDate(dt) {
  return new Date(dt).toLocaleDateString('ru-RU')
}

const avgGrade = computed(() => {
  if (!grades.value.length) return '—'
  const sum = grades.value.reduce((a, g) => a + g.grade, 0)
  return (sum / grades.value.length).toFixed(1)
})
</script>

<style scoped>
.avg-block {
  margin-top: 16px;
  padding: 16px 20px;
  background: var(--bg-2);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  font-size: 15px;
}
</style>
