<template>
  <Teleport to="body">
    <div class="fixed inset-0 z-50 flex items-center justify-center p-4">
      <div class="fixed inset-0 bg-ink-800/30" @click="$emit('close')" />
      <div class="card relative z-50 w-full max-w-md p-6">
        <div class="flex justify-between items-center mb-6">
          <h2 class="font-display text-2xl text-[var(--ink)]">Invite member</h2>
          <button @click="$emit('close')" class="btn-ghost p-1 text-[var(--ink-2)]">✕</button>
        </div>

        <form @submit.prevent="handleInvite" class="space-y-4">
          <div>
            <label class="label block mb-2">Email address</label>
            <input v-model="email" type="email" required class="input" placeholder="friend@example.com" />
          </div>

          <p v-if="error" class="text-sm text-red-500">{{ error }}</p>
          <p v-if="success" class="text-sm text-sage-500">Invitation sent!</p>

          <button type="submit" :disabled="loading" class="btn-primary w-full flex justify-center">
            {{ loading ? 'Sending…' : 'Send invitation' }}
          </button>
        </form>
      </div>
    </div>
  </Teleport>
</template>

<script setup>
import { ref } from 'vue'
import { useClubsStore } from '@/stores/clubs'

const props = defineProps({ clubId: String })
const emit = defineEmits(['close'])
const clubs = useClubsStore()

const email = ref('')
const loading = ref(false)
const error = ref('')
const success = ref(false)

async function handleInvite() {
  error.value = ''
  success.value = false
  loading.value = true
  try {
    await clubs.inviteMember(props.clubId, email.value)
    success.value = true
    email.value = ''
    setTimeout(() => emit('close'), 1500)
  } catch (e) {
    error.value = e.response?.data?.email?.[0] || e.response?.data?.detail || 'Could not send invitation.'
  } finally {
    loading.value = false
  }
}
</script>
