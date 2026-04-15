<template>
  <div class="messages-page">
    <div class="page-header" style="margin-bottom:16px">
      <h2 class="page-title">Сообщения</h2>
    </div>

    <div class="chat-layout">
      <!-- Список чатов -->
      <div class="chat-list">
        <!-- Поиск + кнопка нового чата -->
        <div class="chat-list-toolbar">
          <input
            v-model="contactSearch"
            class="contact-search"
            placeholder="Поиск..."
          />
          <button class="new-chat-btn" title="Новый чат" @click="newChatOpen = !newChatOpen">＋</button>
        </div>

        <!-- Дропдаун выбора контакта -->
        <div v-if="newChatOpen" class="contact-picker">
          <div class="contact-picker-title">Выберите собеседника</div>
          <input v-model="pickerSearch" class="contact-search" placeholder="Поиск по имени..." style="margin:8px 12px;width:calc(100% - 24px)" />
          <div class="contact-picker-list">
            <div
              v-for="u in filteredContacts"
              :key="u.id"
              class="contact-picker-item"
              @click="startChat(u)"
            >
              <div class="chat-avatar sm" :style="{ background: avatarColor(u.full_name) }">
                {{ initials(u.full_name) }}
              </div>
              <div>
                <div class="contact-picker-name">{{ u.full_name }}</div>
                <div class="contact-picker-role">{{ roleLabel(u.role) }}</div>
              </div>
            </div>
            <div v-if="filteredContacts.length === 0" style="padding:12px;text-align:center;color:var(--text-muted);font-size:13px">
              Не найдено
            </div>
          </div>
        </div>

        <!-- Открытые чаты -->
        <div class="chat-list-section">Личные сообщения</div>
        <div v-if="visibleUsers.length === 0" class="chat-list-empty">
          Нажмите ＋ чтобы начать чат
        </div>
        <div
          v-for="u in visibleUsers"
          :key="'user-' + u.id"
          :class="['chat-item', activeChatId === 'user-' + u.id && 'active']"
          @click="openPersonalChat(u)"
        >
          <div class="chat-avatar" :style="{ background: avatarColor(u.full_name) }">
            {{ initials(u.full_name) }}
          </div>
          <div class="chat-item-info">
            <div class="chat-item-name">{{ u.full_name }}</div>
            <div class="chat-item-preview">{{ roleLabel(u.role) }}</div>
          </div>
        </div>

        <template v-if="workGroups.length">
          <div class="chat-list-section">Групповые чаты</div>
          <div
            v-for="wg in workGroups"
            :key="'wg-' + wg.id"
            :class="['chat-item', activeChatId === 'wg-' + wg.id && 'active']"
            @click="openGroupChat(wg)"
          >
            <div class="chat-avatar" style="background:#dcfce7;color:#166534;font-size:11px">ГР</div>
            <div class="chat-item-info">
              <div class="chat-item-name">{{ wg.name }}</div>
              <div class="chat-item-preview">Групповой чат</div>
            </div>
          </div>
        </template>
      </div>

      <!-- Окно чата -->
      <div class="chat-window">
        <template v-if="activeChatId">
          <div class="chat-header">
            <div class="chat-header-avatar" :style="{ background: activeUser ? avatarColor(activeUser.full_name) : '#dcfce7' }">
              {{ activeUser ? initials(activeUser.full_name) : 'ГР' }}
            </div>
            <div>
              <div class="chat-header-name">{{ activeTitle }}</div>
              <div class="chat-header-sub">{{ activeSubtitle }}</div>
            </div>
          </div>
          <div class="chat-messages" ref="messagesEl">
            <div
              v-for="msg in messages"
              :key="msg.id"
              :class="['msg', msg.sender_id === auth.user.id ? 'own' : 'other']"
            >
              <div class="msg-bubble">{{ msg.content }}</div>
              <div class="msg-time">{{ formatTime(msg.created_at) }}</div>
            </div>
          </div>
          <div class="chat-input-row">
            <input
              v-model="inputText"
              placeholder="Введите сообщение..."
              @keydown.enter.prevent="sendMessage"
            />
            <button class="btn btn-primary" @click="sendMessage">Отправить</button>
          </div>
        </template>
        <div v-else class="chat-empty">Выберите чат или начните новый</div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, nextTick } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { usersApi, chatApi } from '@/api'

const auth = useAuthStore()

// Все контакты (загружаются через /users/contacts)
const allContacts = ref([])
// Пользователи, с которыми уже открыт чат (показываются в списке)
const openedChats = ref([])
const workGroups = ref([])
const messages = ref([])
const activeChatId = ref(null)
const activeUser = ref(null)
const activeWorkGroup = ref(null)
const inputText = ref('')
const messagesEl = ref(null)
const newChatOpen = ref(false)
const contactSearch = ref('')
const pickerSearch = ref('')
let ws = null

onMounted(async () => {
  try {
    const { data } = await usersApi.contacts()
    allContacts.value = data
  } catch { /* */ }
})

onUnmounted(() => ws?.close())

// Контакты в поиске дропдауна (исключаем уже открытые)
const filteredContacts = computed(() => {
  const q = pickerSearch.value.trim().toLowerCase()
  return allContacts.value.filter(u => {
    const alreadyOpen = openedChats.value.some(o => o.id === u.id)
    const matchSearch = !q || u.full_name.toLowerCase().includes(q)
    return !alreadyOpen && matchSearch
  })
})

// Видимые чаты в левой панели с поиском
const visibleUsers = computed(() => {
  const q = contactSearch.value.trim().toLowerCase()
  if (!q) return openedChats.value
  return openedChats.value.filter(u => u.full_name.toLowerCase().includes(q))
})

function startChat(user) {
  newChatOpen.value = false
  pickerSearch.value = ''
  if (!openedChats.value.some(u => u.id === user.id)) {
    openedChats.value.unshift(user)
  }
  openPersonalChat(user)
}

async function openPersonalChat(user) {
  ws?.close()
  activeUser.value = user
  activeWorkGroup.value = null
  activeChatId.value = 'user-' + user.id

  const { data } = await chatApi.personalMessages(user.id)
  messages.value = data
  scrollDown()

  const token = auth.accessToken
  const proto = location.protocol === 'https:' ? 'wss' : 'ws'
  ws = new WebSocket(`${proto}://${location.host}/api/ws/chat/${user.id}?token=${token}`)
  ws.onmessage = (e) => {
    messages.value.push(JSON.parse(e.data))
    scrollDown()
  }
}

async function openGroupChat(wg) {
  ws?.close()
  activeWorkGroup.value = wg
  activeUser.value = null
  activeChatId.value = 'wg-' + wg.id

  const { data } = await chatApi.groupMessages(wg.id)
  messages.value = data
  scrollDown()

  const token = auth.accessToken
  const proto = location.protocol === 'https:' ? 'wss' : 'ws'
  ws = new WebSocket(`${proto}://${location.host}/api/ws/groups/${wg.id}/chat?token=${token}`)
  ws.onmessage = (e) => {
    messages.value.push(JSON.parse(e.data))
    scrollDown()
  }
}

function sendMessage() {
  if (!inputText.value.trim() || !ws || ws.readyState !== WebSocket.OPEN) return
  ws.send(inputText.value.trim())
  inputText.value = ''
}

function scrollDown() {
  nextTick(() => {
    if (messagesEl.value) messagesEl.value.scrollTop = messagesEl.value.scrollHeight
  })
}

const activeTitle = computed(() => {
  if (activeUser.value) return activeUser.value.full_name
  if (activeWorkGroup.value) return activeWorkGroup.value.name
  return ''
})

const activeSubtitle = computed(() => {
  if (activeUser.value) return roleLabel(activeUser.value.role)
  return 'Групповой чат'
})

function initials(name) {
  return name.split(' ').slice(0, 2).map(p => p[0]).join('').toUpperCase()
}

function avatarColor(name) {
  const colors = ['#dbeafe', '#dcfce7', '#fef3c7', '#ede9fe', '#fce7f3']
  let hash = 0
  for (const c of name) hash = (hash + c.charCodeAt(0)) % colors.length
  return colors[hash]
}

function roleLabel(role) {
  return { admin: 'Администратор', teacher: 'Преподаватель', student: 'Студент' }[role] || role
}

function formatTime(dt) {
  return new Date(dt).toLocaleTimeString('ru-RU', { hour: '2-digit', minute: '2-digit' })
}
</script>

<style scoped>
.messages-page { display:flex;flex-direction:column;height:calc(100vh - 130px); }

.chat-list-toolbar {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 12px;
  border-bottom: 1px solid var(--border);
}
.contact-search {
  flex: 1;
  padding: 6px 10px;
  border: 1px solid var(--border);
  border-radius: var(--radius);
  background: var(--bg-3);
  color: var(--text);
  font-size: 13px;
}
.contact-search:focus { outline: none; border-color: var(--accent); }
.new-chat-btn {
  width: 32px;
  height: 32px;
  border-radius: var(--radius);
  border: 1px solid var(--border);
  background: var(--bg-3);
  color: var(--accent);
  font-size: 18px;
  line-height: 1;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  transition: background .15s;
}
.new-chat-btn:hover { background: var(--accent); color: #fff; }

.contact-picker {
  border-bottom: 1px solid var(--border);
  background: var(--bg-2);
}
.contact-picker-title {
  padding: 8px 12px 0;
  font-size: 11px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: .04em;
  color: var(--text-muted);
}
.contact-picker-list {
  max-height: 220px;
  overflow-y: auto;
  padding: 4px 0 8px;
}
.contact-picker-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 7px 12px;
  cursor: pointer;
}
.contact-picker-item:hover { background: var(--bg-3); }
.contact-picker-name { font-size: 13px; font-weight: 500; color: var(--text); }
.contact-picker-role { font-size: 11px; color: var(--text-muted); }

.chat-avatar.sm { width:30px;height:30px;font-size:11px;flex-shrink:0; }

.chat-list-empty {
  padding: 16px 12px;
  font-size: 12px;
  color: var(--text-muted);
  text-align: center;
}

/* Шапка активного чата */
.chat-header {
  display: flex;
  align-items: center;
  gap: 12px;
}
.chat-header-avatar {
  width: 38px;
  height: 38px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 13px;
  font-weight: 700;
  flex-shrink: 0;
}
.chat-header-name { font-size: 15px; font-weight: 600; color: var(--text); }
.chat-header-sub { font-size: 12px; color: var(--text-muted); }

.chat-empty { flex:1;display:flex;align-items:center;justify-content:center;color:var(--text-muted);font-size:15px; }
</style>
