<template>
  <div v-if="club">
    <!-- Club header -->
    <div class="mb-6">
      <RouterLink to="/" class="label text-[var(--ink-2)] hover:text-terracotta-500 transition-colors mb-4 inline-block">
        ← ALL CLUBS
      </RouterLink>
      <div class="flex items-start justify-between">
        <div>
          <h1 class="font-display text-display-md text-[var(--ink)]">{{ club.name }}</h1>
          <p v-if="club.description" class="text-[var(--ink-2)] mt-1 max-w-xl">{{ club.description }}</p>
          <p class="label mt-2">{{ club.member_count }} {{ club.member_count === 1 ? 'MEMBER' : 'MEMBERS' }}</p>
        </div>
        <div v-if="isAdmin" class="flex gap-2">
          <button @click="showInviteModal = true" class="btn-secondary text-sm">Invite</button>
        </div>
      </div>
    </div>

    <div class="rule mb-0" />

    <!-- Tabs -->
    <nav class="flex gap-6 mb-8 pt-1">
      <RouterLink
        v-for="tab in tabs"
        :key="tab.name"
        :to="{ name: tab.route }"
        class="tab"
        :class="{ 'tab-active': $route.name === tab.route }"
      >
        {{ tab.label }}
      </RouterLink>
    </nav>

    <!-- Tab content -->
    <RouterView />

    <!-- Invite modal -->
    <InviteModal v-if="showInviteModal" :club-id="club.id" @close="showInviteModal = false" />
  </div>

  <div v-else-if="loading" class="py-24 text-center">
    <p class="font-display text-2xl italic text-[var(--ink-2)]">Loading…</p>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, provide } from 'vue'
import { useRoute } from 'vue-router'
import { useClubsStore } from '@/stores/clubs'
import { useAuthStore } from '@/stores/auth'
import { useBooksStore } from '@/stores/books'
import InviteModal from '@/components/club/InviteModal.vue'

const route = useRoute()
const clubsStore = useClubsStore()
const auth = useAuthStore()
const booksStore = useBooksStore()

const loading = ref(false)
const showInviteModal = ref(false)

const club = computed(() => clubsStore.currentClub)
const isAdmin = computed(() => club.value?.my_role === 'admin')

provide('club', club)
provide('isAdmin', isAdmin)

const tabs = [
  { label: 'FEED', route: 'club-feed' },
  { label: 'BOOKS', route: 'club-books' },
  { label: 'MEETINGS', route: 'club-meetings' },
  { label: 'MEMBERS', route: 'club-members' },
]

onMounted(async () => {
  loading.value = true
  await clubsStore.fetchClub(route.params.id)
  await booksStore.fetchBooks(route.params.id)
  await booksStore.fetchVotingSession(route.params.id)
  loading.value = false
})
</script>
