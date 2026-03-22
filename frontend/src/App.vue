<template>
  <div class="app">
    <RouterView />
  </div>
</template>

<script setup lang="ts">
</script>

<style>
* {
  box-sizing: border-box;
}
body {
  margin: 0;
  font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
  background: #0f1419;
  color: #e7e9ea;
  min-height: 100vh;
}
.app {
  min-height: 100vh;
}
</style>
