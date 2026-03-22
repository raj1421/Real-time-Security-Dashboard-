<template>
  <div class="auth-page">
    <div class="auth-card mfa-card">
      <h1>Set up MFA</h1>
      <p class="subtitle">Scan the QR code with Google Authenticator or another TOTP app</p>
      <div v-if="setup" class="mfa-setup">
        <div class="qr-wrap" v-html="setup.qr_svg"></div>
        <p class="manual-label">Or enter manually:</p>
        <code class="secret">{{ setup.secret }}</code>
        <div class="field">
          <label for="code">Enter 6-digit code to verify</label>
          <input
            id="code"
            v-model="code"
            type="text"
            maxlength="6"
            placeholder="000000"
            inputmode="numeric"
            pattern="[0-9]*"
            autocomplete="one-time-code"
          />
        </div>
        <p v-if="error" class="error">{{ error }}</p>
        <button @click="verify" :disabled="loading || code.length !== 6">Enable MFA</button>
      </div>
      <div v-else-if="loadingSetup" class="loading">Loading...</div>
      <p class="footer">
        <RouterLink to="/dashboard">Skip for now</RouterLink>
      </p>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { mfaApi } from '@/api/client'

const router = useRouter()
const setup = ref<{ secret: string; provisioning_uri: string; qr_svg: string } | null>(null)
const loadingSetup = ref(true)
const code = ref('')
const error = ref('')
const loading = ref(false)

onMounted(async () => {
  try {
    const { data } = await mfaApi.setup()
    setup.value = data
  } catch (e: unknown) {
    const err = e as { response?: { status?: number } }
    if (err.response?.status === 400) {
      router.push('/dashboard')
    } else {
      error.value = 'Failed to load MFA setup'
    }
  } finally {
    loadingSetup.value = false
  }
})

async function verify() {
  if (!setup.value || code.value.length !== 6) return
  error.value = ''
  loading.value = true
  try {
    await mfaApi.verify(code.value, setup.value.secret)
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
.qr-wrap {
  display: flex;
  justify-content: center;
  margin-bottom: 1rem;
}
.qr-wrap :deep(svg) {
  width: 200px;
  height: 200px;
}
.manual-label {
  font-size: 0.875rem;
  color: #8b98a5;
  margin: 0.5rem 0;
}
.secret {
  display: block;
  padding: 0.5rem;
  background: #192734;
  border-radius: 6px;
  font-size: 0.9rem;
  word-break: break-all;
  margin-bottom: 1rem;
}
.field {
  margin-bottom: 1rem;
}
.field label {
  display: block;
  margin-bottom: 0.25rem;
  font-size: 0.875rem;
  color: #8b98a5;
}
.field input {
  width: 100%;
  padding: 0.75rem;
  border: 1px solid #38444d;
  border-radius: 8px;
  background: #192734;
  color: #e7e9ea;
  font-size: 1.25rem;
  letter-spacing: 0.25em;
  text-align: center;
}
.field input:focus {
  outline: none;
  border-color: #1d9bf0;
}
button {
  width: 100%;
  padding: 0.75rem;
  background: #1d9bf0;
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
}
button:hover:not(:disabled) {
  background: #1a8cd8;
}
button:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}
.error {
  color: #f4212e;
  font-size: 0.875rem;
  margin: 0.5rem 0;
}
.loading {
  text-align: center;
  color: #8b98a5;
}
.footer {
  margin-top: 1.5rem;
  text-align: center;
}
.footer a {
  color: #1d9bf0;
  text-decoration: none;
}
.footer a:hover {
  text-decoration: underline;
}
</style>
