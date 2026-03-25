<template>
  <div class="max-w-lg mx-auto">
    <RouterLink to="/" class="label text-[var(--ink-2)] hover:text-terracotta-500 mb-8 inline-block">← BACK</RouterLink>
    <h1 class="font-display text-display-sm text-[var(--ink)] mb-2">New Book Club</h1>
    <p class="text-[var(--ink-2)] mb-8">Create a space for reading together</p>

    <form @submit.prevent="handleCreate" class="space-y-5">
      <div>
        <label class="label block mb-2">Club name</label>
        <input v-model="form.name" type="text" required maxlength="100" class="input" placeholder="The Midnight Readers" />
      </div>
      <div>
        <label class="label block mb-2">Description <span class="normal-case font-normal text-[var(--ink-2)]">(optional)</span></label>
        <textarea v-model="form.description" class="textarea" rows="3" placeholder="What's this club about?" />
      </div>

      <p v-if="error" class="text-sm text-red-500">{{ error }}</p>

      <div class="flex gap-3 pt-2">
        <button type="submit" :disabled="loading" class="btn-primary">
          {{ loading ? 'Creating…' : 'Create club' }}
        </button>
        <RouterLink to="/" class="btn-secondary">Cancel</RouterLink>
      </div>
    </form>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useClubsStore } from '@/stores/clubs'

const router = useRouter()
const clubsStore = useClubsStore()
const form = ref({ name: '', description: '' })
const loading = ref(false)
const error = ref('')

async function handleCreate() {
  error.value = ''
  loading.value = true
  try {
    const club = await clubsStore.createClub(form.value)
    router.push({ name: 'club-feed', params: { id: club.id } })
  } catch (e) {
    error.value = e.response?.data?.non_field_errors?.[0] || 'Could not create club.'
  } finally {
    loading.value = false
  }
}
</script>
