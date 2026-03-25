<template>
  <div class="min-h-screen bg-app flex">
    <div class="hidden lg:flex w-1/2 bg-ink-800 flex-col justify-between p-12">
      <div class="font-display text-3xl italic text-cream-100">Litora</div>
      <div>
        <p class="font-display text-6xl text-cream-100 leading-tight italic mb-6">
          Start your<br />reading circle.
        </p>
        <p class="label text-ink-300">UP TO 5 CLUBS · UNLIMITED MEMORIES</p>
      </div>
      <div class="label text-ink-400">© {{ new Date().getFullYear() }} Litora</div>
    </div>

    <div class="flex-1 flex items-center justify-center p-8">
      <div class="w-full max-w-md">
        <div class="mb-10">
          <div class="font-display italic text-2xl text-terracotta-500 lg:hidden mb-6">Litora</div>
          <h1 class="font-display text-4xl text-[var(--ink)] mb-2">Create account</h1>
          <p class="text-sm text-[var(--ink-2)]">Join the reading community</p>
        </div>

        <a href="/api/auth/social/google/login/" class="flex items-center justify-center gap-3 w-full border border-app rounded-pill py-3 text-sm text-[var(--ink)] hover:border-terracotta-500 transition-colors mb-6">
          <svg class="w-4 h-4" viewBox="0 0 24 24"><path fill="#4285F4" d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z"/><path fill="#34A853" d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z"/><path fill="#FBBC05" d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z"/><path fill="#EA4335" d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z"/></svg>
          Continue with Google
        </a>

        <div class="flex items-center gap-3 mb-6">
          <div class="rule flex-1" />
          <span class="label text-xs">or</span>
          <div class="rule flex-1" />
        </div>

        <form @submit.prevent="handleRegister" class="space-y-4">
          <div>
            <label class="label block mb-2">Username</label>
            <input v-model="form.username" type="text" required class="input" placeholder="yourname" />
          </div>
          <div>
            <label class="label block mb-2">Email</label>
            <input v-model="form.email" type="email" required class="input" placeholder="you@example.com" />
          </div>
          <div>
            <label class="label block mb-2">Password</label>
            <input v-model="form.password1" type="password" required class="input" placeholder="••••••••" />
          </div>
          <div>
            <label class="label block mb-2">Confirm password</label>
            <input v-model="form.password2" type="password" required class="input" placeholder="••••••••" />
          </div>

          <div v-if="errors.length" class="space-y-1">
            <p v-for="e in errors" :key="e" class="text-sm text-red-500">{{ e }}</p>
          </div>

          <button type="submit" :disabled="loading" class="btn-primary w-full flex justify-center">
            <span v-if="loading">Creating account…</span>
            <span v-else>Create account</span>
          </button>
        </form>

        <p class="mt-6 text-sm text-center text-[var(--ink-2)]">
          Already have an account?
          <RouterLink to="/login" class="text-terracotta-500 hover:text-terracotta-600">Sign in</RouterLink>
        </p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const router = useRouter()
const auth = useAuthStore()
const form = ref({ username: '', email: '', password1: '', password2: '' })
const loading = ref(false)
const errors = ref([])

async function handleRegister() {
  errors.value = []
  loading.value = true
  try {
    await auth.register(form.value.email, form.value.username, form.value.password1, form.value.password2)
    router.push('/')
  } catch (e) {
    const data = e.response?.data || {}
    errors.value = Object.values(data).flat()
  } finally {
    loading.value = false
  }
}
</script>
