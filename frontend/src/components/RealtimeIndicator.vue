<template>
  <span :class="['realtime', connected ? 'connected' : 'disconnected']">
    <span class="dot"></span>
    {{ connected ? 'Live' : 'Reconnecting...' }}
  </span>
</template>

<script setup lang="ts">
defineProps<{
  connected: boolean
}>()
</script>

<style scoped>
.realtime {
  display: inline-flex;
  align-items: center;
  gap: 0.35rem;
  font-size: 0.8rem;
  color: #8b98a5;
}
.realtime .dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #8b98a5;
}
.realtime.connected .dot {
  background: #00ba7c;
  animation: pulse 1.5s infinite;
}
@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.4; }
}
</style>
