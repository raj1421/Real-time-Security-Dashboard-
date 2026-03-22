import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { LoginAttempt, Stats } from '@/api/client'
import { dashboardApi } from '@/api/client'

export const useDashboardStore = defineStore('dashboard', () => {
  const attempts = ref<LoginAttempt[]>([])
  const stats = ref<Stats | null>(null)
  const loading = ref(false)
  const wsConnected = ref(false)

  async function fetchAttempts(limit = 50, offset = 0) {
    loading.value = true
    try {
      const { data } = await dashboardApi.attempts(limit, offset)
      attempts.value = data
    } finally {
      loading.value = false
    }
  }

  async function fetchStats(sinceHours = 24) {
    const { data } = await dashboardApi.stats(sinceHours)
    stats.value = data
  }

  function addAttempt(attempt: LoginAttempt & { user_id?: number | null }, currentUserId: number | null) {
    if (currentUserId != null && attempt.user_id !== currentUserId) return
    attempts.value = [{ ...attempt, user_id: undefined } as LoginAttempt, ...attempts.value]
  }

  function setWsConnected(v: boolean) {
    wsConnected.value = v
  }

  return {
    attempts,
    stats,
    loading,
    wsConnected,
    fetchAttempts,
    fetchStats,
    addAttempt,
    setWsConnected,
  }
})
