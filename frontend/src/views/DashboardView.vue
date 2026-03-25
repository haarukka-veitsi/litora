<template>
  <div>
    <!-- Header -->
    <div class="flex items-end justify-between mb-8">
      <div>
        <p class="label mb-2">GOOD {{ timeOfDay }},</p>
        <h1 class="font-display text-display-sm text-[var(--ink)]">{{ auth.user?.username }}</h1>
      </div>
      <RouterLink to="/clubs/new" class="btn-primary">
        + New Club
      </RouterLink>
    </div>

    <div class="rule mb-8" />

    <!-- Loading -->
    <div v-if="loading" class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
      <div v-for="i in 3" :key="i" class="card p-6 animate-pulse">
        <div class="h-4 bg-cream-300 dark:bg-ink-700 rounded mb-3 w-1/2" />
        <div class="h-8 bg-cream-300 dark:bg-ink-700 rounded mb-2" />
        <div class="h-4 bg-cream-300 dark:bg-ink-700 rounded w-2/3" />
      </div>
    </div>

    <!-- Clubs grid -->
    <div v-else-if="clubs.clubs.length" class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
      <ClubCard v-for="club in clubs.clubs" :key="club.id" :club="club" />
    </div>

    <!-- Empty state -->
    <div v-else class="text-center py-24">
      <p class="font-display text-5xl italic text-[var(--ink-2)] mb-4">No clubs yet</p>
      <p class="text-sm text-[var(--ink-2)] mb-8">Create your first book club or wait for an invitation</p>
      <RouterLink to="/clubs/new" class="btn-primary">Create a club</RouterLink>
    </div>
  </div>
</template>

<script setup>
import { onMounted, computed, ref } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { useClubsStore } from '@/stores/clubs'
import ClubCard from '@/components/club/ClubCard.vue'

const auth = useAuthStore()
const clubs = useClubsStore()
const loading = ref(false)

const timeOfDay = computed(() => {
  const h = new Date().getHours()
  if (h < 12) return 'MORNING'
  if (h < 17) return 'AFTERNOON'
  return 'EVENING'
})

onMounted(async () => {
  loading.value = true
  await clubs.fetchClubs()
  loading.value = false
})
</script>
