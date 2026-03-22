import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

const TOKEN_KEY = 'token'
const TEMP_TOKEN_KEY = 'temp_token'

function parseJwtPayload(token: string): { sub?: string } | null {
  try {
    const base64 = token.split('.')[1]
    if (!base64) return null
    return JSON.parse(atob(base64.replace(/-/g, '+').replace(/_/g, '/'))) as { sub?: string }
  } catch {
    return null
  }
}

export const useAuthStore = defineStore('auth', () => {
  const token = ref<string | null>(localStorage.getItem(TOKEN_KEY))
  const tempToken = ref<string | null>(localStorage.getItem(TEMP_TOKEN_KEY))

  const isAuthenticated = computed(() => !!token.value)
  const hasMfaPending = computed(() => !!tempToken.value)
  const userId = computed(() => {
    const t = token.value || tempToken.value
    if (!t) return null
    const p = parseJwtPayload(t)
    return p?.sub ? parseInt(p.sub, 10) : null
  })

  function setToken(t: string) {
    token.value = t
    localStorage.setItem(TOKEN_KEY, t)
    tempToken.value = null
    localStorage.removeItem(TEMP_TOKEN_KEY)
  }

  function setTempToken(t: string) {
    tempToken.value = t
    localStorage.setItem(TEMP_TOKEN_KEY, t)
  }

  function logout() {
    token.value = null
    tempToken.value = null
    localStorage.removeItem(TOKEN_KEY)
    localStorage.removeItem(TEMP_TOKEN_KEY)
  }

  return {
    token,
    tempToken,
    isAuthenticated,
    hasMfaPending,
    userId,
    setToken,
    setTempToken,
    logout,
  }
})
