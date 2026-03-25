<template>
  <div class="min-h-screen bg-app flex items-center justify-center p-8">
    <div class="max-w-md w-full text-center">
      <div class="font-display text-3xl italic text-terracotta-500 mb-8">Litora</div>

      <div v-if="loading" class="card p-8">
        <p class="font-display text-2xl italic text-[var(--ink-2)]">Loading invitation…</p>
      </div>

      <div v-else-if="accepted" class="card p-8">
        <p class="font-display text-3xl text-[var(--ink)] mb-2">Welcome to the club!</p>
        <p class="text-[var(--ink-2)] mb-6">You've joined <strong>{{ clubName }}</strong></p>
        <RouterLink to="/" class="btn-primary inline-flex">Go to Dashboard</RouterLink>
      </div>

      <div v-else-if="error" class="card p-8">
        <p class="font-display text-2xl text-[var(--ink)] mb-2">Something went wrong</p>
        <p class="text-[var(--ink-2)] mb-6">{{ error }}</p>
        <RouterLink to="/" class="btn-secondary inline-flex">Go to Dashboard</RouterLink>
      </div>

      <div v-else class="card p-8">
        <p class="label mb-2">YOU'VE BEEN INVITED</p>
        <p class="font-display text-3xl text-[var(--ink)] mb-6">Join the book club</p>
        <div v-if="!isAuthenticated" class="mb-6">
          <p class="text-sm text-[var(--ink-2)] mb-4">Sign in or create an account to accept</p>
          <RouterLink :to="{ name: 'login' }" class="btn-primary inline-flex">Sign in to accept</RouterLink>
        </div>
        <div v-else class="flex gap-3 justify-center">
          <button @click="accept" class="btn-primary">Accept invitation</button>
          <button @click="decline" class="btn-secondary">Decline</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useClubsStore } from '@/stores/clubs'

const route = useRoute()
const auth = useAuthStore()
const clubs = useClubsStore()

const loading = ref(false)
const accepted = ref(false)
const error = ref('')
const clubName = ref('')
const isAuthenticated = auth.isAuthenticated

async function accept() {
  loading.value = true
  try {
    const club = await clubs.acceptInvitation(route.params.token)
    clubName.value = club.name
    accepted.value = true
  } catch (e) {
    error.value = e.response?.data?.detail || 'Failed to accept invitation.'
  } finally {
    loading.value = false
  }
}

async function decline() {
  await clubs.declineInvitation(route.params.token)
  error.value = 'Invitation declined.'
}
</script>
