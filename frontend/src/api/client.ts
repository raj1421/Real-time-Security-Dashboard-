import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || '',
  headers: { 'Content-Type': 'application/json' },
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

api.interceptors.response.use(
  (r) => r,
  (err) => {
    if (err.response?.status === 401) {
      localStorage.removeItem('token')
      window.location.href = '/login'
    }
    return Promise.reject(err)
  }
)

export interface RegisterPayload {
  email: string
  password: string
}

export interface LoginPayload {
  email: string
  password: string
}

export interface LoginResponse {
  mfa_required: boolean
  temp_token?: string
  access_token?: string
  token_type: string
}

export interface MfaSetupResponse {
  secret: string
  provisioning_uri: string
  qr_svg: string
}

export interface LoginAttempt {
  id: number
  email_attempted: string
  success: boolean
  ip_address: string | null
  user_agent: string | null
  failure_reason: string | null
  created_at: string
}

export interface Stats {
  total: number
  success: number
  failed: number
  since_hours: number
}

export interface MeResponse {
  id: number
  email: string
  mfa_enabled: boolean
}

export const authApi = {
  me: () => api.get<MeResponse>('/api/auth/me'),
  register: (p: RegisterPayload) => api.post<{ access_token: string }>('/api/auth/register', p),
  login: (p: LoginPayload) => api.post<LoginResponse>('/api/auth/login', p),
  loginMfa: (tempToken: string, totpCode: string) =>
    api.post<{ access_token: string }>('/api/auth/login/mfa', { temp_token: tempToken, totp_code: totpCode }),
}

export const mfaApi = {
  setup: () => api.get<MfaSetupResponse>('/api/mfa/setup'),
  verify: (totpCode: string, secret: string) =>
    api.post('/api/mfa/verify', { totp_code: totpCode, secret }),
  disable: (totpCode: string) => api.post('/api/mfa/disable', { totp_code: totpCode }),
}

export const dashboardApi = {
  attempts: (limit = 50, offset = 0) =>
    api.get<LoginAttempt[]>('/api/dashboard/attempts', { params: { limit, offset } }),
  stats: (sinceHours = 24) =>
    api.get<Stats>('/api/dashboard/stats', { params: { since_hours: sinceHours } }),
}

export default api
