<template>
  <div class="auth-page">
    <div class="auth-card">
      <h1>Security Dashboard</h1>
      <p class="subtitle">Sign in to monitor your login activity</p>
      <form @submit.prevent="handleLogin" class="auth-form">
        <div class="field">
          <label for="email">Email</label>
          <input
            id="email"
            v-model="email"
            type="email"
            required
            placeholder="you@example.com"
          />
        </div>
        <div class="field">
          <label for="password">Password</label>
          <input
            id="password"
            v-model="password"
            type="password"
            required
            placeholder="••••••••"
          />
        </div>
        <p v-if="error" class="error">{{ error }}</p>
        <button type="submit" :disabled="loading">Sign in</button>
      </form>
      <p class="footer">
        Don't have an account? <RouterLink to="/register">Register</RouterLink>
      </p>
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
const email = ref('')
const password = ref('')
const error = ref('')
const loading = ref(false)

async function handleLogin() {
  error.value = ''
  loading.value = true
  try {
    const { data } = await authApi.login({ email: email.value, password: password.value })
    if (data.mfa_required && data.temp_token) {
      auth.setTempToken(data.temp_token)
      router.push('/mfa-verify')
    } else if (data.access_token) {
      auth.setToken(data.access_token)
      router.push('/mfa-setup')
    }
  } catch (e: unknown) {
    const err = e as { response?: { data?: { detail?: string } } }
    error.value = err.response?.data?.detail || 'Login failed'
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
.auth-form .field {
  margin-bottom: 1rem;
}
.auth-form label {
  display: block;
  margin-bottom: 0.25rem;
  font-size: 0.875rem;
  color: #8b98a5;
}
.auth-form input {
  width: 100%;
  padding: 0.75rem;
  border: 1px solid #38444d;
  border-radius: 8px;
  background: #192734;
  color: #e7e9ea;
  font-size: 1rem;
}
.auth-form input:focus {
  outline: none;
  border-color: #1d9bf0;
}
.auth-form button {
  width: 100%;
  padding: 0.75rem;
  margin-top: 0.5rem;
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
.footer {
  margin-top: 1.5rem;
  text-align: center;
  color: #8b98a5;
  font-size: 0.9rem;
}
.footer a {
  color: #1d9bf0;
  text-decoration: none;
}
.footer a:hover {
  text-decoration: underline;
}
</style>
