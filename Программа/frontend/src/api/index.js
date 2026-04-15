import axios from 'axios'
import { useAuthStore } from '@/stores/auth'

const api = axios.create({
  baseURL: '/api',
})

api.interceptors.request.use((config) => {
  const auth = useAuthStore()
  if (auth.accessToken) {
    config.headers.Authorization = `Bearer ${auth.accessToken}`
  }
  return config
})

api.interceptors.response.use(
  (res) => res,
  async (err) => {
    const auth = useAuthStore()
    if (err.response?.status === 401 && auth.refreshToken) {
      try {
        const { data } = await axios.post('/api/auth/refresh', { refresh_token: auth.refreshToken })
        auth.accessToken = data.access_token
        err.config.headers.Authorization = `Bearer ${data.access_token}`
        return api.request(err.config)
      } catch {
        auth.logout()
      }
    }
    return Promise.reject(err)
  }
)

export default api

// ─── Auth ────────────────────────────────────────────────────────────────────
export const authApi = {
  login: (email, password) => api.post('/auth/login', { email, password }),
  logout: () => api.post('/auth/logout'),
}

// ─── Users ───────────────────────────────────────────────────────────────────
export const usersApi = {
  list: (search) => api.get('/users', { params: { search } }),
  create: (data) => api.post('/users', data),
  get: (id) => api.get(`/users/${id}`),
  update: (id, data) => api.patch(`/users/${id}`, data),
  delete: (id) => api.delete(`/users/${id}`),
  updateRole: (id, role) => api.patch(`/users/${id}/role`, { role }),
  me: () => api.get('/users/me'),
  updateMe: (data) => api.patch('/users/me', data),
  myGrades: () => api.get('/users/me/grades'),
  getGroup: (id) => api.get(`/users/${id}/group`),
}

// ─── Groups ──────────────────────────────────────────────────────────────────
export const groupsApi = {
  list: () => api.get('/groups'),
  create: (data) => api.post('/groups', data),
  get: (id) => api.get(`/groups/${id}`),
  update: (id, data) => api.patch(`/groups/${id}`, data),
  delete: (id) => api.delete(`/groups/${id}`),
  setTeacher: (id, teacher_id) => api.patch(`/groups/${id}/teacher`, { teacher_id }),
  my: () => api.get('/groups/my'),
  students: (id) => api.get(`/groups/${id}/students`),
  addStudent: (gid, uid) => api.post(`/groups/${gid}/students/${uid}`),
  removeStudent: (gid, uid) => api.delete(`/groups/${gid}/students/${uid}`),
}

// ─── Disciplines ─────────────────────────────────────────────────────────────
export const disciplinesApi = {
  list: () => api.get('/disciplines'),
  create: (data) => api.post('/disciplines', data),
  get: (id) => api.get(`/disciplines/${id}`),
  update: (id, data) => api.patch(`/disciplines/${id}`, data),
  delete: (id) => api.delete(`/disciplines/${id}`),
  my: () => api.get('/disciplines/my'),
}

// ─── Assignments ─────────────────────────────────────────────────────────────
export const assignmentsApi = {
  list: (params) => api.get('/assignments', { params }),
  create: (data) => api.post('/assignments', data),
  get: (id) => api.get(`/assignments/${id}`),
  update: (id, data) => api.patch(`/assignments/${id}`, data),
  delete: (id) => api.delete(`/assignments/${id}`),
  updateStatus: (id, status) => api.patch(`/assignments/${id}/status`, { status }),
}

// ─── Work Groups ─────────────────────────────────────────────────────────────
export const workGroupsApi = {
  list: (aid) => api.get(`/assignments/${aid}/groups`),
  create: (aid, data) => api.post(`/assignments/${aid}/groups`, data),
  update: (aid, gid, data) => api.patch(`/assignments/${aid}/groups/${gid}`, data),
  delete: (aid, gid) => api.delete(`/assignments/${aid}/groups/${gid}`),
  listMembers: (aid, gid) => api.get(`/assignments/${aid}/groups/${gid}/members`),
  addMember: (aid, gid, user_id) => api.post(`/assignments/${aid}/groups/${gid}/members`, { user_id }),
  removeMember: (aid, gid, uid) => api.delete(`/assignments/${aid}/groups/${gid}/members/${uid}`),
}

// ─── Grades ──────────────────────────────────────────────────────────────────
export const gradesApi = {
  list: (aid) => api.get(`/assignments/${aid}/grades`),
  create: (aid, data) => api.post(`/assignments/${aid}/grades`, data),
  update: (aid, gid, data) => api.patch(`/assignments/${aid}/grades/${gid}`, data),
  delete: (aid, gid) => api.delete(`/assignments/${aid}/grades/${gid}`),
}

// ─── Attachments ─────────────────────────────────────────────────────────────
export const attachmentsApi = {
  list: (aid) => api.get(`/assignments/${aid}/attachments`),
  upload: (aid, file) => {
    const fd = new FormData()
    fd.append('file', file)
    return api.post(`/assignments/${aid}/attachments`, fd, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  },
  download: (id) => `/api/attachments/${id}/file`,
  delete: (id) => api.delete(`/attachments/${id}`),
}

