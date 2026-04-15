<template>
  <div>
    <div class="page-header">
      <h2 class="page-title">Моя группа</h2>
    </div>

    <div v-if="loading" class="empty-state">Загрузка...</div>

    <div v-else-if="!myGroup" class="empty-state">
      Вы не состоите ни в одной учебной группе
    </div>

    <div v-else>
      <!-- Карточка группы -->
      <div class="group-card">
        <div class="group-card-header">
          <div class="group-name">{{ myGroup.name }}</div>
          <span v-if="myGroup.course" class="course-badge">{{ myGroup.course }} курс</span>
        </div>
        <div v-if="myGroup.disciplines.length > 0" class="group-row">
          <span class="group-label">Дисциплины:</span>
          <div class="chips">
            <span v-for="d in myGroup.disciplines" :key="d.id" class="chip">{{ d.name }}</span>
          </div>
        </div>
        <div v-if="myGroup.teacher" class="group-row">
          <span class="group-label">Преподаватель:</span>
          <span class="group-value">{{ myGroup.teacher.full_name }}</span>
        </div>
      </div>

      <!-- Состав группы -->
      <div class="section-title">Состав группы</div>
      <div v-if="membersLoading" class="empty-state">Загрузка...</div>
      <div v-else-if="members.length === 0" class="empty-state">Нет студентов в группе</div>
      <div v-else class="members-grid">
        <div
          v-for="(s, idx) in members"
          :key="s.id"
          :class="['member-card', s.id === currentUserId && 'member-card-me']"
        >
          <div class="member-avatar">{{ initials(s.full_name) }}</div>
          <div class="member-info">
            <div class="member-name">
              {{ s.full_name }}
              <span v-if="s.id === currentUserId" class="me-label">Я</span>
            </div>
            <div class="member-email">{{ s.email }}</div>
          </div>
          <span class="member-num">{{ idx + 1 }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { groupsApi } from '@/api'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const currentUserId = computed(() => auth.user?.id)

const loading = ref(true)
const myGroup = ref(null)
const members = ref([])
const membersLoading = ref(false)

onMounted(async () => {
  try {
    const { data } = await groupsApi.my()
    myGroup.value = data[0] || null
    if (myGroup.value) {
      membersLoading.value = true
      const { data: students } = await groupsApi.students(myGroup.value.id)
      members.value = students
      membersLoading.value = false
    }
  } finally {
    loading.value = false
  }
})

function initials(fullName) {
  const parts = (fullName || '').trim().split(/\s+/)
  return parts.slice(0, 2).map(p => p[0] || '').join('').toUpperCase()
}
</script>

<style scoped>
.empty-state { color:var(--text-muted);padding:32px 0;text-align:center;font-size:15px; }

.group-card {
  background:var(--bg-2);border:1px solid var(--border);border-radius:var(--radius);
  padding:20px 24px;margin-bottom:24px;display:flex;flex-direction:column;gap:10px;
}
.group-card-header { display:flex;align-items:center;gap:12px; }
.group-name { font-size:22px;font-weight:700;color:var(--text); }
.course-badge {
  display:inline-block;background:var(--bg-3);border:1px solid var(--border);
  border-radius:20px;padding:3px 12px;font-size:13px;font-weight:600;color:var(--text-muted);
}
.group-row { display:flex;align-items:center;gap:8px;flex-wrap:wrap; }
.group-label { font-size:13px;color:var(--text-muted);white-space:nowrap; }
.group-value { font-size:14px;color:var(--text);font-weight:500; }

.chips { display:flex;flex-wrap:wrap;gap:5px; }
.chip {
  display:inline-block;background:var(--bg-3);border:1px solid var(--border);
  border-radius:20px;padding:2px 10px;font-size:12px;color:var(--text-muted);
}

.section-title { font-size:16px;font-weight:700;color:var(--text);margin-bottom:12px; }

.members-grid { display:flex;flex-direction:column;gap:8px; }
.member-card {
  display:flex;align-items:center;gap:14px;
  background:var(--bg-2);border:1px solid var(--border);border-radius:var(--radius);
  padding:10px 16px;
}
.member-card-me { border-color:var(--accent);background:var(--bg-3); }

.member-avatar {
  width:38px;height:38px;border-radius:50%;
  background:var(--accent);color:#fff;
  display:flex;align-items:center;justify-content:center;
  font-size:13px;font-weight:700;flex-shrink:0;
}
.member-info { flex:1;min-width:0; }
.member-name { font-size:14px;font-weight:600;color:var(--text);display:flex;align-items:center;gap:6px; }
.member-email { font-size:12px;color:var(--text-muted);margin-top:2px; }
.me-label {
  display:inline-block;background:var(--accent);color:#fff;
  border-radius:20px;padding:1px 7px;font-size:11px;font-weight:600;
}
.member-num { font-size:13px;color:var(--text-muted);min-width:20px;text-align:right; }
</style>
