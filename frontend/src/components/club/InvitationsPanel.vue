<template>
  <Teleport to="body">
    <div class="fixed inset-0 flex items-center justify-center p-4">
      <div class="fixed inset-0 bg-ink-800/30 z-40" @click="$emit('close')" />
      <div class="card relative z-50 w-full max-w-md p-6 max-h-[80vh] overflow-y-auto">
        <div class="flex justify-between items-center mb-6">
          <h2 class="font-display text-2xl text-[var(--ink)]">Invitations</h2>
          <button @click="$emit('close')" class="btn-ghost p-1 text-[var(--ink-2)]">✕</button>
        </div>

        <div v-if="loading" class="text-center py-8">
          <p class="text-[var(--ink-2)]">Loading…</p>
        </div>

        <div v-else-if="invitations.length === 0" class="text-center py-8">
          <p class="font-display text-xl italic text-[var(--ink-2)]">No pending invitations</p>
        </div>

        <div v-else class="space-y-4">
          <div v-for="inv in invitations" :key="inv.id" class="border border-app rounded-card p-4">
            <p class="font-display text-lg text-[var(--ink)]">{{ inv.club.name }}</p>
            <p class="text-sm text-[var(--ink-2)] mt-1">
              Invited by <strong>{{ inv.invited_by.username }}</strong>
            </p>
            <p class="label text-xs mt-1">EXPIRES {{ formatDate(inv.expires_at) }}</p>
            <div class="flex gap-2 mt-3">
              <button @click="accept(inv)" class="btn-primary text-sm">Accept</button>
              <button @click="decline(inv)" class="btn-secondary text-sm">Decline</button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </Teleport>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useClubsStore } from '@/stores/clubs'

const emit = defineEmits(['close', 'accepted'])
const clubs = useClubsStore()

const invitations = ref([])
const loading = ref(false)

function formatDate(dt) {
  return new Date(dt).toLocaleDateString('en', { month: 'short', day: 'numeric' }).toUpperCase()
}

async function accept(inv) {
  await clubs.acceptInvitation(inv.id)
  invitations.value = invitations.value.filter(i => i.id !== inv.id)
  emit('accepted')
}

async function decline(inv) {
  await clubs.declineInvitation(inv.id)
  invitations.value = invitations.value.filter(i => i.id !== inv.id)
}

onMounted(async () => {
  loading.value = true
  invitations.value = await clubs.fetchMyInvitations()
  loading.value = false
})
</script>