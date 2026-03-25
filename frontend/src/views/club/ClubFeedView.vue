<template>
  <div>
    <div class="grid grid-cols-1 lg:grid-cols-3 gap-8">
      <!-- Main feed -->
      <div class="lg:col-span-2 space-y-6">
        <div v-if="currentBook" class="card p-6">
          <p class="label mb-3">CURRENTLY READING</p>
          <div class="flex gap-4">
            <img v-if="currentBook.cover" :src="currentBook.cover" class="w-16 h-24 object-cover rounded-book flex-shrink-0" />
            <div v-else class="w-16 h-24 bg-cream-300 dark:bg-ink-700 flex-shrink-0" />
            <div>
              <h3 class="font-display text-xl text-[var(--ink)]">{{ currentBook.title }}</h3>
              <p class="text-sm text-[var(--ink-2)]">{{ currentBook.author }}</p>
              <RouterLink :to="{ name: 'club-books' }" class="label text-terracotta-500 text-xs mt-2 inline-block hover:underline">SEE BOOKS →</RouterLink>
            </div>
          </div>
        </div>

        <div v-if="booksStore.votingSession?.status === 'open'" class="card p-6 border-terracotta-500/30">
          <p class="label text-terracotta-500 mb-2">VOTING IN PROGRESS</p>
          <p class="text-sm text-[var(--ink-2)] mb-3">The club is voting for the next book. Cast your vote!</p>
          <RouterLink :to="{ name: 'club-books' }" class="btn-primary text-sm inline-flex">Go to Voting</RouterLink>
        </div>

        <div v-if="nextMeeting" class="card p-6">
          <p class="label mb-3">NEXT MEETING</p>
          <div class="flex items-start gap-4">
            <div class="text-center">
              <div class="font-display text-3xl text-terracotta-500">{{ formatDay(nextMeeting.scheduled_at) }}</div>
              <div class="label text-xs">{{ formatMonth(nextMeeting.scheduled_at) }}</div>
            </div>
            <div class="rule-vertical w-px bg-[var(--border)] self-stretch mx-2" />
            <div>
              <h3 class="font-display text-xl text-[var(--ink)]">{{ nextMeeting.title }}</h3>
              <p class="label text-xs mt-1">{{ nextMeeting.type.toUpperCase() }} · {{ formatTime(nextMeeting.scheduled_at) }}</p>
              <RouterLink :to="{ name: 'club-meetings' }" class="label text-terracotta-500 text-xs mt-2 inline-block hover:underline">SEE ALL MEETINGS →</RouterLink>
            </div>
          </div>
        </div>
      </div>

      <!-- Sidebar -->
      <div class="space-y-6">
        <div class="card p-5">
          <p class="label mb-3">MEMBERS</p>
          <div class="space-y-2">
            <div v-for="m in members.slice(0, 5)" :key="m.id" class="flex items-center gap-3">
              <div class="w-7 h-7 rounded-full bg-terracotta-500/20 flex items-center justify-center flex-shrink-0">
                <span class="text-terracotta-500 text-xs uppercase">{{ m.user.username[0] }}</span>
              </div>
              <span class="text-sm text-[var(--ink)]">{{ m.user.username }}</span>
              <span v-if="m.role === 'admin'" class="label text-xs ml-auto">ADMIN</span>
            </div>
          </div>
          <RouterLink :to="{ name: 'club-members' }" class="label text-terracotta-500 text-xs mt-3 inline-block hover:underline">ALL MEMBERS →</RouterLink>
        </div>

        <div v-if="finishedCount > 0" class="card p-5">
          <p class="label mb-1">BOOKS READ</p>
          <p class="font-display text-4xl text-[var(--ink)]">{{ finishedCount }}</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, inject } from 'vue'
import { useBooksStore } from '@/stores/books'
import { useClubsStore } from '@/stores/clubs'
import api from '@/composables/useApi'

const club = inject('club')
const booksStore = useBooksStore()

const members = ref([])
const meetings = ref([])

const currentBook = computed(() => booksStore.books.find(b => b.status === 'current'))
const finishedCount = computed(() => booksStore.books.filter(b => b.status === 'finished').length)
const nextMeeting = computed(() => {
  const now = new Date()
  return meetings.value.find(m => new Date(m.scheduled_at) > now)
})

function formatDay(dt) { return new Date(dt).getDate() }
function formatMonth(dt) { return new Date(dt).toLocaleString('en', { month: 'short' }).toUpperCase() }
function formatTime(dt) { return new Date(dt).toLocaleTimeString('en', { hour: '2-digit', minute: '2-digit' }) }

onMounted(async () => {
  if (!club.value) return
  const [mem, meet] = await Promise.all([
    api.get(`/clubs/${club.value.id}/members/`),
    api.get(`/meetings/${club.value.id}/meetings/`)
  ])
  members.value = mem.data.results || mem.data
  meetings.value = meet.data.results || meet.data
})
</script>
