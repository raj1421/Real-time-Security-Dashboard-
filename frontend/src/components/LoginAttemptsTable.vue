<template>
  <div class="table-wrap">
    <div v-if="loading && attempts.length === 0" class="loading">Loading attempts...</div>
    <table v-else class="table">
      <thead>
        <tr>
          <th>Time</th>
          <th>Email</th>
          <th>Status</th>
          <th>IP</th>
          <th>Reason</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="a in attempts" :key="a.id" :class="{ success: a.success, failed: !a.success }">
          <td>{{ formatTime(a.created_at) }}</td>
          <td>{{ a.email_attempted }}</td>
          <td>
            <span :class="['badge', a.success ? 'badge-ok' : 'badge-fail']">
              {{ a.success ? 'Success' : 'Failed' }}
            </span>
          </td>
          <td>{{ a.ip_address || '—' }}</td>
          <td>{{ a.failure_reason || '—' }}</td>
        </tr>
      </tbody>
    </table>
    <p v-if="!loading && attempts.length === 0" class="empty">No login attempts yet</p>
  </div>
</template>

<script setup lang="ts">
import type { LoginAttempt } from '@/api/client'

defineProps<{
  attempts: LoginAttempt[]
  loading: boolean
}>()

function formatTime(iso: string) {
  if (!iso) return '—'
  const d = new Date(iso)
  return d.toLocaleString()
}
</script>

<style scoped>
.table-wrap {
  background: #15202b;
  border: 1px solid #38444d;
  border-radius: 12px;
  overflow: hidden;
}
.loading, .empty {
  padding: 2rem;
  text-align: center;
  color: #8b98a5;
}
.table {
  width: 100%;
  border-collapse: collapse;
}
.table th {
  text-align: left;
  padding: 0.75rem 1rem;
  font-size: 0.75rem;
  color: #8b98a5;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  border-bottom: 1px solid #38444d;
}
.table td {
  padding: 0.75rem 1rem;
  border-bottom: 1px solid #38444d;
  font-size: 0.9rem;
}
.table tbody tr:last-child td {
  border-bottom: none;
}
.table tbody tr:hover {
  background: #192734;
}
.badge {
  display: inline-block;
  padding: 0.2rem 0.5rem;
  border-radius: 4px;
  font-size: 0.75rem;
  font-weight: 600;
}
.badge-ok {
  background: rgba(0, 186, 124, 0.2);
  color: #00ba7c;
}
.badge-fail {
  background: rgba(244, 33, 46, 0.2);
  color: #f4212e;
}
</style>
