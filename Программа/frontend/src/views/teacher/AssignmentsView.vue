<template>
  <div>
    <div class="page-header">
      <div>
        <h2 class="page-title">Задания – {{ currentGroup?.name || 'все группы' }}</h2>
      </div>
      <div style="display:flex;gap:10px;align-items:center">
        <select v-model="selectedGroupId" style="width:180px">
          <option :value="null">Все группы</option>
          <option v-for="g in groups" :key="g.id" :value="g.id">{{ g.name }}</option>
        </select>
        <button class="btn btn-outline" @click="openCreate">+ Создать задание</button>
      </div>
    </div>

    <div class="kanban">
      <div
        v-for="col in columns"
        :key="col.status"
        class="kanban-col"
        :data-status="col.status"
        @dragover.prevent
        @drop="onDrop($event, col.status)"
        :class="{ 'drag-over': dragOverCol === col.status }"
        @dragenter="dragOverCol = col.status"
        @dragleave="dragOverCol = null"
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
            @click="openEdit(a)"
          >
            <div class="kanban-card-title">{{ a.title }}</div>
            <div class="kanban-card-desc">{{ a.description }}</div>
            <div v-if="a.deadline" :class="['kanban-card-deadline', isOverdue(a) && 'overdue']">
              до {{ formatDate(a.deadline) }}
            </div>
            <div v-if="a.attachmentCount" class="kanban-card-files">
              📎 {{ a.attachmentCount }}
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Модалка задания -->
    <div v-if="modal" class="modal-overlay" @click.self="closeModal">
      <div class="modal assignment-modal">
        <h3 class="modal-title">{{ modal.id ? 'Редактировать задание' : 'Новое задание' }}</h3>
        <div class="form-group">
          <label>Название</label>
          <input v-model="modal.title" placeholder="Лабораторная №1" />
        </div>
        <div class="form-group">
          <label>Описание</label>
          <textarea v-model="modal.description" rows="3" placeholder="Описание задания..." style="resize:vertical"></textarea>
        </div>
        <div class="form-row">
          <div class="form-group">
            <label>Дедлайн</label>
            <input v-model="modal.deadlineInput" type="datetime-local" />
          </div>
          <div class="form-group">
            <label>Статус</label>
            <select v-model="modal.status">
              <option value="not_started">Не начато</option>
              <option value="in_progress">В работе</option>
              <option value="on_review">На проверке</option>
              <option value="completed">Завершено</option>
            </select>
          </div>
        </div>
        <div class="form-group">
          <label>Группа</label>
          <select v-model="modal.group_id">
            <option :value="null">— не назначена —</option>
            <option v-for="g in groups" :key="g.id" :value="g.id">{{ g.name }}</option>
          </select>
        </div>
        <div class="form-group">
          <label>Дисциплина</label>
          <select v-model="modal.discipline_id">
            <option :value="null">— не назначена —</option>
            <option v-for="d in disciplines" :key="d.id" :value="d.id">{{ d.name }}</option>
          </select>
        </div>
        <label style="display:flex;align-items:center;gap:8px;margin-bottom:16px;cursor:pointer">
          <input type="checkbox" v-model="modal.is_group" style="width:auto" />
          Групповое задание
        </label>

        <!-- Прикреплённые файлы (только для существующего задания) -->
        <div v-if="modal.id" class="attachments-section">
          <div class="attachments-label">Прикреплённые файлы</div>
          <div v-if="attachments.length" class="attachments-list">
            <div v-for="att in attachments" :key="att.id" class="attachment-item">
              <span class="attachment-icon">{{ fileIcon(att.original_name) }}</span>
              <a :href="attachmentsApi.download(att.id)" target="_blank" class="attachment-name">
                {{ att.original_name }}
              </a>
              <span class="attachment-size">{{ formatSize(att.file_size) }}</span>
              <button class="attachment-del" @click.stop="removeAttachment(att.id)" title="Удалить">✕</button>
            </div>
          </div>
          <div v-else class="attachments-empty">Файлы не прикреплены</div>

          <label v-if="attachments.length < 5" class="upload-btn">
            <input
              type="file"
              accept=".txt,.doc,.docx,.pdf"
              style="display:none"
              @change="onFileChange"
              ref="fileInput"
            />
            <span>+ Прикрепить файл</span>
          </label>
          <p v-if="uploadError" class="error-msg">{{ uploadError }}</p>
        </div>
        <p v-if="modal.id === undefined || !modal.id" class="text-muted" style="font-size:12px;margin-bottom:12px">
          Файлы можно прикрепить после создания задания
        </p>

        <p v-if="modalError" class="error-msg">{{ modalError }}</p>
        <div class="form-actions">
          <button v-if="modal.id" class="btn btn-danger" style="margin-right:auto" @click="doDelete">Удалить</button>
          <button class="btn btn-outline" @click="closeModal">Отмена</button>
          <button class="btn btn-primary" @click="save">Сохранить</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { assignmentsApi, groupsApi, disciplinesApi, attachmentsApi } from '@/api'

const assignments = ref([])
const groups = ref([])
const disciplines = ref([])
const selectedGroupId = ref(null)
const modal = ref(null)
const modalError = ref('')
const dragOverCol = ref(null)
let draggedId = null

const attachments = ref([])
const uploadError = ref('')
const fileInput = ref(null)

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

const columns = [
  { status: 'not_started', label: 'Не начато' },
  { status: 'in_progress', label: 'В работе' },
  { status: 'on_review', label: 'На проверке' },
  { status: 'completed', label: 'Завершено' },
]

const currentGroup = computed(() => groups.value.find(g => g.id === selectedGroupId.value))

function byStatus(status) {
  return assignments.value.filter(a => {
    if (selectedGroupId.value && a.group_id !== selectedGroupId.value) return false
    return a.status === status
  })
}

async function load() {
  const [a, g, d] = await Promise.all([
    assignmentsApi.list(),
    groupsApi.my(),
    disciplinesApi.my(),
  ])
  assignments.value = a.data
  groups.value = g.data
  disciplines.value = d.data
}

onMounted(load)

function formatDate(dt) {
  return new Date(dt).toLocaleDateString('ru-RU', { day: '2-digit', month: '2-digit', year: 'numeric' })
}

function isOverdue(a) {
  return a.deadline && new Date(a.deadline) < new Date() && a.status !== 'completed'
}

function openCreate() {
  modal.value = { title: '', description: '', deadlineInput: '', status: 'not_started', is_group: false, group_id: selectedGroupId.value, discipline_id: null }
  attachments.value = []
  uploadError.value = ''
  modalError.value = ''
}

async function openEdit(a) {
  modal.value = {
    ...a,
    deadlineInput: a.deadline ? new Date(a.deadline).toISOString().slice(0, 16) : '',
  }
  modalError.value = ''
  uploadError.value = ''
  attachments.value = []
  const { data } = await attachmentsApi.list(a.id)
  attachments.value = data
  // Обновляем счётчик на карточке
  const card = assignments.value.find(x => x.id === a.id)
  if (card) card.attachmentCount = data.length
}

function closeModal() {
  modal.value = null
  attachments.value = []
  uploadError.value = ''
}

async function save() {
  modalError.value = ''
  const payload = {
    title: modal.value.title,
    description: modal.value.description,
    deadline: modal.value.deadlineInput ? new Date(modal.value.deadlineInput).toISOString() : null,
    is_group: modal.value.is_group,
    group_id: modal.value.group_id,
    discipline_id: modal.value.discipline_id,
  }
  try {
    if (modal.value.id) {
      await assignmentsApi.update(modal.value.id, payload)
      if (modal.value.status) await assignmentsApi.updateStatus(modal.value.id, modal.value.status)
    } else {
      await assignmentsApi.create(payload)
    }
    modal.value = null
    attachments.value = []
    load()
  } catch (e) {
    modalError.value = e.response?.data?.detail || 'Ошибка'
  }
}

async function doDelete() {
  await assignmentsApi.delete(modal.value.id)
  modal.value = null
  attachments.value = []
  load()
}

async function onFileChange(e) {
  const file = e.target.files?.[0]
  if (!fileInput.value) return
  fileInput.value.value = ''
  if (!file) return
  uploadError.value = ''
  try {
    const { data } = await attachmentsApi.upload(modal.value.id, file)
    attachments.value.push(data)
    const card = assignments.value.find(x => x.id === modal.value.id)
    if (card) card.attachmentCount = attachments.value.length
  } catch (e) {
    uploadError.value = e.response?.data?.detail || 'Ошибка загрузки файла'
  }
}

async function removeAttachment(id) {
  await attachmentsApi.delete(id)
  attachments.value = attachments.value.filter(a => a.id !== id)
  const card = assignments.value.find(x => x.id === modal.value?.id)
  if (card) card.attachmentCount = attachments.value.length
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
</script>

<style scoped>
.form-row { display:flex;gap:16px; }
.form-row .form-group { flex:1; }
.error-msg { color:var(--danger);font-size:13px;margin-bottom:8px; }

.kanban-col.drag-over {
  background: rgba(59, 91, 219, 0.06);
  border-radius: var(--radius);
  outline: 2px dashed var(--accent);
}
.kanban-card[draggable="true"] { cursor: grab; }
.kanban-card[draggable="true"]:active { cursor: grabbing; opacity: 0.6; }

.kanban-card-files {
  font-size: 11px;
  color: var(--text-muted);
  margin-top: 4px;
}

/* Модалка задания — шире, со скроллом */
.assignment-modal {
  max-width: 580px;
  max-height: 90vh;
  overflow-y: auto;
}

/* Секция вложений */
.attachments-section {
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 12px 14px;
  margin-bottom: 16px;
}

.attachments-label {
  font-size: 13px;
  font-weight: 600;
  color: var(--text-muted);
  margin-bottom: 8px;
}

.attachments-empty {
  font-size: 13px;
  color: var(--text-muted);
  margin-bottom: 8px;
}

.attachments-list {
  display: flex;
  flex-direction: column;
  gap: 6px;
  margin-bottom: 10px;
}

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

.attachment-del {
  background: none;
  border: none;
  color: var(--text-muted);
  cursor: pointer;
  font-size: 12px;
  padding: 2px 4px;
  flex-shrink: 0;
  line-height: 1;
  border-radius: 4px;
}
.attachment-del:hover { color: var(--danger); background: rgba(192,57,43,0.08); }

.upload-btn {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  border: 1px dashed var(--border);
  border-radius: var(--radius);
  font-size: 13px;
  color: var(--accent);
  cursor: pointer;
  transition: background 0.15s;
}
.upload-btn:hover { background: var(--bg-3); }
</style>
