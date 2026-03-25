<template>
  <div>
    <div class="flex justify-end mb-6">
      <button v-if="isAdmin" @click="showInvite = true" class="btn-primary text-sm">+ Invite Member</button>
    </div>

    <div class="space-y-2">
      <div
        v-for="m in members"
        :key="m.id"
        class="card p-4 flex items-center gap-4"
      >
        <div class="w-10 h-10 rounded-full bg-terracotta-500/15 flex items-center justify-center flex-shrink-0">
          <span class="font-display text-lg text-terracotta-500 italic">{{ m.user.username[0].toUpperCase() }}</span>
        </div>
        <div class="flex-1">
          <p class="font-medium text-[var(--ink)]">{{ m.user.username }}</p>
          <p v-if="m.user.bio" class="text-xs text-[var(--ink-2)] mt-0.5">{{ m.user.bio }}</p>
        </div>
        <div class="flex items-center gap-3">
          <span class="label text-xs">{{ m.role.toUpperCase() }}</span>
          <span class="label text-xs text-[var(--ink-2)]">SINCE {{ formatDate(m.joined_at) }}</span>
        </div>
      </div>
    </div>

    <InviteModal v-if="showInvite" :club-id="club.id" @close="showInvite = false" />
  </div>
</template>

<script setup>
import { ref, onMounted, inject } from 'vue'
import { useClubsStore } from '@/stores/clubs'
import InviteModal from '@/components/club/InviteModal.vue'

const club = inject('club')
const isAdmin = inject('isAdmin')
const clubsStore = useClubsStore()

const members = ref([])
const showInvite = ref(false)

function formatDate(dt) {
  return new Date(dt).toLocaleDateString('en', { month: 'short', year: 'numeric' }).toUpperCase()
}

onMounted(async () => {
  members.value = await clubsStore.fetchMembers(club.value.id)
})
</script>
