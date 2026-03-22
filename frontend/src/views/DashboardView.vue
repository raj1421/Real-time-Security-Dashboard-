<template>
  <div class="dashboard">
    <header class="header">
      <h1>Security Dashboard</h1>
      <div class="header-actions">
        <RealtimeIndicator :connected="dashboard.wsConnected" />
        <RouterLink to="/mfa-setup" class="link">MFA Settings</RouterLink>
        <button @click="logout" class="btn-logout">Log out</button>
      </div>
    </header>
    <main class="main">
      <StatsCards :stats="dashboard.stats" :loading="dashboard.loading" />
      <section class="section">
        <h2>Login Attempts</h2>
        <LoginAttemptsTable :attempts="dashboard.attempts" :loading="dashboard.loading" />
      </section>
    </main>
  </div>
</template>

<script setup lang="ts">
import { onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useDashboardStore } from '@/stores/dashboard'
import StatsCards from '@/components/StatsCards.vue'
import LoginAttemptsTable from '@/components/LoginAttemptsTable.vue'
import RealtimeIndicator from '@/components/RealtimeIndicator.vue'

const router = useRouter()
const auth = useAuthStore()
const dashboard = useDashboardStore()

let ws: WebSocket | null = null

function getWsUrl() {
  const base = import.meta.env.VITE_API_URL || ''
  if (base) {
    const url = new URL(base)
    const wsProtocol = url.protocol === 'https:' ? 'wss:' : 'ws:'
    return `${wsProtocol}//${url.host}/ws/dashboard`
  }
  const wsProtocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
  return `${wsProtocol}//${window.location.host}/ws/dashboard`
}

function connectWs() {
  const url = getWsUrl()
  ws = new WebSocket(url)
  ws.onopen = () => dashboard.setWsConnected(true)
  ws.onclose = () => {
    dashboard.setWsConnected(false)
    setTimeout(connectWs, 3000)
  }
  ws.onmessage = (e) => {
    try {
      const msg = JSON.parse(e.data)
      if (msg.type === 'new_attempt' && msg.data) {
        dashboard.addAttempt(msg.data, auth.userId)
      }
    } catch {}
  }
}

function logout() {
  auth.logout()
  router.push('/login')
}

onMounted(async () => {
  await dashboard.fetchAttempts()
  await dashboard.fetchStats()
  connectWs()
})

onUnmounted(() => {
  if (ws) ws.close()
})
</script>

<style scoped>
.dashboard {
  min-height: 100vh;
  padding: 1.5rem;
}
.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 2rem;
  flex-wrap: wrap;
  gap: 1rem;
}
.header h1 {
  margin: 0;
  font-size: 1.5rem;
}
.header-actions {
  display: flex;
  align-items: center;
  gap: 1rem;
}
.link {
  color: #1d9bf0;
  text-decoration: none;
  font-size: 0.9rem;
}
.link:hover {
  text-decoration: underline;
}
.btn-logout {
  padding: 0.5rem 1rem;
  background: transparent;
  border: 1px solid #38444d;
  color: #e7e9ea;
  border-radius: 8px;
  cursor: pointer;
  font-size: 0.9rem;
}
.btn-logout:hover {
  background: #192734;
}
.main {
  max-width: 900px;
}
.section {
  margin-top: 1.5rem;
}
.section h2 {
  margin: 0 0 1rem;
  font-size: 1.1rem;
  color: #8b98a5;
}
</style>
