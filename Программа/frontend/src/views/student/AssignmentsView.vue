<template>
  <div>
    <div class="page-header">
      <h2 class="page-title">Задания</h2>
      <select v-model="selectedDisciplineId" style="width:220px">
        <option :value="null">Все дисциплины</option>
        <option v-for="d in disciplines" :key="d.id" :value="d.id">{{ d.name }}</option>
      </select>
    </div>

    <div class="kanban">
      <div
        v-for="col in columns"
        :key="col.status"
        class="kanban-col"
        :data-status="col.status"
        :class="{ 'drag-over': dragOverCol === col.status }"
        @dragover.prevent
        @dragenter="dragOverCol = col.status"
        @dragleave="dragOverCol = null"
        @drop="onDrop($event, col.status)"
      >
        <div class="kanban-col-title">{{ col.label }}</div>
        <div class="kanban-cards">
          <div
            v-for="a in byStatus(col.status)"
            :key="a.id"
            class="kanban-card"
            draggable="true"
            @dragstart="onDragStart($event, a)"
            @dragend="dragOverCol = null"
            @click="openDetail(a)"
          >
            <div class="kanban-card-title">{{ a.title }}</div>
            <div class="kanban-card-desc">{{ a.description }}</div>
            <div v-if="a.deadline" :class="['kanban-card-deadline', isOverdue(a) && 'overdue']">
              до {{ formatDate(a.deadline) }}
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Детали задания -->
    <div v-if="modal" class="modal-overlay" @click.self="modal = null">
      <div class="modal" style="max-width:500px">
        <h3 class="modal-title">{{ modal.title }}</h3>
        <p v-if="modal.description" style="color:var(--text-muted);margin-bottom:16px">{{ modal.description }}</p>
        <p v-if="modal.deadline" style="margin-bottom:16px">
          Дедлайн: <strong>{{ formatDate(modal.deadline) }}</strong>
        </p>

        <!-- Вложения -->
        <div v-if="modalAttachments.length" class="attachments-section">
          <div class="attachments-label">Прикреплённые файлы</div>
          <div class="attachments-list">
            <div v-for="att in modalAttachments" :key="att.id" class="attachment-item">
              <span class="attachment-icon">{{ fileIcon(att.original_name) }}</span>
              <a :href="attachmentsApi.download(att.id)" target="_blank" class="attachment-name">
                {{ att.original_name }}
              </a>
              <span class="attachment-size">{{ formatSize(att.file_size) }}</span>
            </div>
          </div>
        </div>

        <div class="form-group">
          <label>Изменить статус</label>
          <select v-model="newStatus">
            <option value="not_started">Не начато</option>
            <option value="in_progress">В работе</option>
            <option value="on_review">На проверке</option>
            <option value="completed">Завершено</option>
          </select>
        </div>
        <div class="form-actions">
          <button class="btn btn-outline" @click="modal = null">Закрыть</button>
          <button class="btn btn-primary" @click="changeStatus">Обновить статус</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { assignmentsApi, disciplinesApi, attachmentsApi } from '@/api'

const assignments = ref([])
const disciplines = ref([])
const selectedDisciplineId = ref(null)
const modal = ref(null)
const modalAttachments = ref([])
const newStatus = ref('')
const dragOverCol = ref(null)
let draggedId = null

const columns = [
  { status: 'not_started', label: 'Не начато' },
  { status: 'in_progress', label: 'В работе' },
  { status: 'on_review', label: 'На проверке' },
  { status: 'completed', label: 'Завершено' },
]

function byStatus(status) {
  return assignments.value.filter(a => {
    if (selectedDisciplineId.value && a.discipline_id !== selectedDisciplineId.value) return false
    return a.status === status
  })
}

async function load() {
  const [a, d] = await Promise.all([assignmentsApi.list(), disciplinesApi.list()])
  assignments.value = a.data
  disciplines.value = d.data
}

onMounted(load)

function onDragStart(event, a) {
  draggedId = a.id
  event.dataTransfer.effectAllowed = 'move'
}

async function onDrop(event, newStatus) {
  dragOverCol.value = null
  if (!draggedId) return
  const a = assignments.value.find(x => x.id === draggedId)
  if (!a || a.status === newStatus) return
  a.status = newStatus
  draggedId = null
  try {
    await assignmentsApi.updateStatus(a.id, newStatus)
  } catch {
    load()
  }
}

async function openDetail(a) {
  modal.value = a
  newStatus.value = a.status
  modalAttachments.value = []
  const { data } = await attachmentsApi.list(a.id)
  modalAttachments.value = data
}

function formatSize(bytes) {
  if (bytes < 1024) return bytes + ' Б'
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' КБ'
  return (bytes / 1024 / 1024).toFixed(1) + ' МБ'
}

function fileIcon(name) {
  const ext = name.split('.').pop().toLowerCase()
  return { pdf: '📄', doc: '📝', docx: '📝', txt: '📃' }[ext] || '📎'
}

async function changeStatus() {
  await assignmentsApi.updateStatus(modal.value.id, newStatus.value)
  modal.value.status = newStatus.value
  modal.value = null
}

function formatDate(dt) {
  return new Date(dt).toLocaleDateString('ru-RU', { day: '2-digit', month: '2-digit', year: 'numeric' })
}

function isOverdue(a) {
  return a.deadline && new Date(a.deadline) < new Date() && a.status !== 'completed'
}
</script>

<style scoped>
.kanban-col.drag-over {
  background: rgba(59, 91, 219, 0.06);
  border-radius: var(--radius);
  outline: 2px dashed var(--accent);
}
.kanban-card[draggable="true"] { cursor: grab; }
.kanban-card[draggable="true"]:active { cursor: grabbing; opacity: 0.6; }

.attachments-section {
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 10px 12px;
  margin-bottom: 16px;
}
.attachments-label {
  font-size: 13px;
  font-weight: 600;
  color: var(--text-muted);
  margin-bottom: 8px;
}
.attachments-list { display: flex; flex-direction: column; gap: 6px; }
.attachment-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 6px 8px;
  background: var(--bg-3);
  border-radius: var(--radius);
  font-size: 13px;
}
.attachment-icon { flex-shrink: 0; font-size: 15px; }
.attachment-name {
  flex: 1;
  color: var(--accent);
  text-decoration: none;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.attachment-name:hover { text-decoration: underline; }
.attachment-size {
  white-space: nowrap;
  color: var(--text-muted);
  font-size: 12px;
  flex-shrink: 0;
}
</style>
