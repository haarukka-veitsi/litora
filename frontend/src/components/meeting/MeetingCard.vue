<template>
  <div class="card p-5 flex gap-5">
    <!-- Date block -->
    <div class="text-center flex-shrink-0 w-14">
      <div class="font-display text-3xl text-terracotta-500 leading-none">{{ day }}</div>
      <div class="label text-xs text-[var(--ink-2)] mt-0.5">{{ month }}</div>
      <div class="label text-xs text-[var(--ink-2)]">{{ year }}</div>
    </div>

    <div class="w-px bg-[var(--border)] self-stretch" />

    <!-- Content -->
    <div class="flex-1 min-w-0">
      <div class="flex items-start justify-between gap-2">
        <div>
          <h3 class="font-display text-xl text-[var(--ink)]">{{ meeting.title }}</h3>
          <div class="flex items-center gap-3 mt-1 flex-wrap">
            <span class="label text-xs">{{ meeting.type.toUpperCase() }}</span>
            <span class="label text-xs text-[var(--ink-2)]">{{ time }}</span>
            <span v-if="meeting.location" class="text-xs text-[var(--ink-2)] truncate max-w-xs">{{ meeting.location }}</span>
          </div>
        </div>
        <!-- Book thumb -->
        <img
          v-if="meeting.book?.cover"
          :src="meeting.book.cover"
          class="w-10 h-14 object-cover rounded-book flex-shrink-0"
          :title="meeting.book.title"
        />
      </div>

      <p v-if="meeting.description" class="text-sm text-[var(--ink-2)] mt-2 line-clamp-2">{{ meeting.description }}</p>

      <!-- Book link -->
      <p v-if="meeting.book" class="label text-xs text-terracotta-500 mt-2">
        {{ meeting.book.title.toUpperCase() }}
      </p>

      <!-- RSVP (not for past meetings) -->
      <div v-if="!past" class="flex items-center gap-2 mt-3 flex-wrap">
        <span class="label text-xs text-[var(--ink-2)]">{{ attendingCount }} attending</span>
        <div class="flex gap-1">
          <button
            v-for="opt in rsvpOptions"
            :key="opt.value"
            @click="$emit('rsvp', { meetingId: meeting.id, status: opt.value })"
            class="px-3 py-1 rounded-pill text-xs font-medium transition-colors"
            :class="meeting.my_rsvp === opt.value
              ? 'bg-terracotta-500 text-cream-50'
              : 'border border-app text-[var(--ink-2)] hover:border-terracotta-500 hover:text-terracotta-500'"
          >
            {{ opt.label }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  meeting: Object,
  clubId: String,
  isAdmin: Boolean,
  past: Boolean,
})
defineEmits(['rsvp', 'deleted'])

const dt = computed(() => new Date(props.meeting.scheduled_at))
const day = computed(() => dt.value.getDate())
const month = computed(() => dt.value.toLocaleString('en', { month: 'short' }).toUpperCase())
const year = computed(() => dt.value.getFullYear())
const time = computed(() => dt.value.toLocaleTimeString('en', { hour: '2-digit', minute: '2-digit' }))
const attendingCount = computed(() => props.meeting.rsvps?.filter(r => r.status === 'attending').length || 0)

const rsvpOptions = [
  { value: 'attending', label: '✓ Going' },
  { value: 'maybe', label: '? Maybe' },
  { value: 'not_attending', label: '✗ Can\'t go' },
]
</script>
