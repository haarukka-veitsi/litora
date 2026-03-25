<template>
  <RouterLink :to="{ name: 'club-feed', params: { id: club.id } }" class="card-hover p-6 block group">
    <div class="flex justify-between items-start mb-4">
      <span class="label text-xs">{{ club.member_count }} {{ club.member_count === 1 ? 'MEMBER' : 'MEMBERS' }}</span>
      <span v-if="club.my_role === 'admin'" class="label text-xs text-terracotta-500">ADMIN</span>
    </div>

    <h3 class="font-display text-2xl text-[var(--ink)] group-hover:text-terracotta-500 transition-colors mb-2">
      {{ club.name }}
    </h3>

    <p v-if="club.description" class="text-sm text-[var(--ink-2)] line-clamp-2 mb-4">
      {{ club.description }}
    </p>

    <div class="rule mt-auto" />
    <p class="label text-xs text-[var(--ink-2)] mt-3">
      SINCE {{ formatDate(club.created_at) }}
    </p>
  </RouterLink>
</template>

<script setup>
const props = defineProps({ club: Object })
function formatDate(dt) {
  return new Date(dt).toLocaleDateString('en', { month: 'short', year: 'numeric' }).toUpperCase()
}
</script>
