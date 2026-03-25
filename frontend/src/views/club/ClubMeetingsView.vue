<template>
  <div>
    <div class="flex justify-end mb-6">
      <button v-if="isAdmin" @click="showCreate = true" class="btn-primary text-sm">+ New Meeting</button>
    </div>

    <div v-if="upcoming.length" class="mb-10">
      <div class="flex items-center gap-4 mb-4">
        <h2 class="font-display text-display-xs text-[var(--ink)]">Upcoming</h2>
        <div class="rule flex-1" />
      </div>
      <div class="space-y-4">
        <MeetingCard v-for="m in upcoming" :key="m.id" :meeting="m" :club-id="club.id" :is-admin="isAdmin" @rsvp="onRsvp" @deleted="fetchMeetings" />
      </div>
    </div>

    <div v-if="past.length">
      <div class="flex items-center gap-4 mb-4">
        <h2 class="font-display text-display-xs text-[var(--ink-2)]">Past</h2>
        <div class="rule flex-1" />
      </div>
      <div class="space-y-4 opacity-60">
        <MeetingCard v-for="m in past" :key="m.id" :meeting="m" :club-id="club.id" :is-admin="isAdmin" past />
      </div>
    </div>

    <div v-if="!meetings.length && !loading" class="text-center py-16">
      <p class="font-display text-4xl italic text-[var(--ink-2)] mb-3">No meetings yet</p>
      <button v-if="isAdmin" @click="showCreate = true" class="btn-primary mt-4">Schedule a meeting</button>
    </div>

    <CreateMeetingModal v-if="showCreate" :club-id="club.id" @close="showCreate = false" @created="fetchMeetings" />
  </div>
</template>

<script setup>
import { ref, computed, onMounted, inject } from 'vue'
import api from '@/composables/useApi'
import MeetingCard from '@/components/meeting/MeetingCard.vue'
import CreateMeetingModal from '@/components/meeting/CreateMeetingModal.vue'

const club = inject('club')
const isAdmin = inject('isAdmin')

const meetings = ref([])
const loading = ref(false)
const showCreate = ref(false)

const now = new Date()
const upcoming = computed(() => meetings.value.filter(m => new Date(m.scheduled_at) >= now))
const past = computed(() => meetings.value.filter(m => new Date(m.scheduled_at) < now))

async function fetchMeetings() {
  loading.value = true
  const { data } = await api.get(`/meetings/${club.value.id}/meetings/`)
  meetings.value = data.results || data
  loading.value = false
}

async function onRsvp({ meetingId, status }) {
  await api.post(`/meetings/${club.value.id}/meetings/${meetingId}/rsvp/`, { status })
  await fetchMeetings()
}

onMounted(fetchMeetings)
</script>
