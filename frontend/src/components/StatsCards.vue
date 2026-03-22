<template>
  <div class="stats">
    <div v-if="loading && !stats" class="loading">Loading stats...</div>
    <div v-else-if="stats" class="cards">
      <div class="card">
        <span class="label">Total attempts</span>
        <span class="value">{{ stats.total }}</span>
        <span class="meta">Last {{ stats.since_hours }}h</span>
      </div>
      <div class="card success">
        <span class="label">Successful</span>
        <span class="value">{{ stats.success }}</span>
      </div>
      <div class="card failed">
        <span class="label">Failed</span>
        <span class="value">{{ stats.failed }}</span>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import type { Stats } from '@/api/client'

defineProps<{
  stats: Stats | null
  loading: boolean
}>()
</script>

<style scoped>
.stats {
  margin-bottom: 1.5rem;
}
.loading {
  color: #8b98a5;
  font-size: 0.9rem;
}
.cards {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(140px, 1fr));
  gap: 1rem;
}
.card {
  background: #15202b;
  border: 1px solid #38444d;
  border-radius: 12px;
  padding: 1rem;
}
.card.success .value { color: #00ba7c; }
.card.failed .value { color: #f4212e; }
.card .label {
  display: block;
  font-size: 0.75rem;
  color: #8b98a5;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}
.card .value {
  font-size: 1.5rem;
  font-weight: 700;
}
.card .meta {
  display: block;
  font-size: 0.75rem;
  color: #8b98a5;
  margin-top: 0.25rem;
}
</style>
