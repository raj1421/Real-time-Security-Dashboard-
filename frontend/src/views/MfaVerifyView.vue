<template>
  <div class="auth-page">
    <div class="auth-card">
      <h1>Two-factor verification</h1>
      <p class="subtitle">Enter the 6-digit code from your authenticator app</p>
      <form @submit.prevent="handleVerify" class="auth-form">
        <div class="field">
          <input
            v-model="code"
            type="text"
            maxlength="6"
            placeholder="000000"
            inputmode="numeric"
            pattern="[0-9]*"
            autocomplete="one-time-code"
            class="code-input"
          />
        </div>
        <p v-if="error" class="error">{{ error }}</p>
        <button type="submit" :disabled="loading || code.length !== 6">Verify</button>
      </form>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { authApi } from '@/api/client'

const router = useRouter()
const auth = useAuthStore()
const code = ref('')
const error = ref('')
const loading = ref(false)

async function handleVerify() {
  const tempToken = auth.tempToken
  if (!tempToken || code.value.length !== 6) return
  error.value = ''
  loading.value = true
  try {
    const { data } = await authApi.loginMfa(tempToken, code.value)
    auth.setToken(data.access_token)
    router.push('/dashboard')
  } catch (e: unknown) {
    const err = e as { response?: { data?: { detail?: string } } }
    error.value = err.response?.data?.detail || 'Invalid code'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.auth-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 1rem;
}
.auth-card {
  width: 100%;
  max-width: 400px;
  background: #15202b;
  border-radius: 12px;
  padding: 2rem;
  border: 1px solid #38444d;
}
.auth-card h1 {
  margin: 0 0 0.25rem;
  font-size: 1.5rem;
}
.subtitle {
  color: #8b98a5;
  font-size: 0.9rem;
  margin-bottom: 1.5rem;
}
.code-input {
  width: 100%;
  padding: 1rem;
  font-size: 1.5rem;
  letter-spacing: 0.5em;
  text-align: center;
  border: 1px solid #38444d;
  border-radius: 8px;
  background: #192734;
  color: #e7e9ea;
}
.code-input:focus {
  outline: none;
  border-color: #1d9bf0;
}
.auth-form button {
  width: 100%;
  padding: 0.75rem;
  margin-top: 1rem;
  background: #1d9bf0;
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
}
.auth-form button:hover:not(:disabled) {
  background: #1a8cd8;
}
.auth-form button:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}
.error {
  color: #f4212e;
  font-size: 0.875rem;
  margin: 0.5rem 0;
}
</style>
