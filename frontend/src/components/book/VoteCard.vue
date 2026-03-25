<template>
  <div class="card p-5">
    <div class="flex gap-4 mb-5">
      <div class="w-14 h-20 flex-shrink-0">
        <img v-if="book.cover" :src="book.cover" :alt="book.title" class="w-full h-full object-cover rounded-book" />
        <div v-else class="w-full h-full bg-cream-300 dark:bg-ink-700" />
      </div>
      <div class="flex-1 min-w-0">
        <h4 class="font-display text-xl text-[var(--ink)] leading-tight">{{ book.title }}</h4>
        <p class="text-sm text-[var(--ink-2)] mt-0.5">{{ book.author }}</p>
        <button @click="$emit('view', book)" class="label text-xs text-terracotta-500 hover:underline mt-1 inline-block">DETAILS →</button>
      </div>
    </div>

    <!-- Slider -->
    <div class="space-y-2">
      <div class="flex justify-between items-center">
        <p class="text-xs text-[var(--ink-2)]">How much do you want to read this?</p>
        <span class="font-display text-2xl text-terracotta-500 w-12 text-right tabular-nums">{{ localScore }}</span>
      </div>

      <input
        v-model.number="localScore"
        type="range"
        min="0"
        max="100"
        class="litora-slider w-full"
        :style="sliderBackground"
      />

      <div class="flex justify-between">
        <span class="label text-xs">0</span>
        <span class="label text-xs">100</span>
      </div>
    </div>

    <!-- Submit + avg -->
    <div class="flex items-center justify-between mt-4">
      <div v-if="book.avg_vote_score !== null" class="text-xs text-[var(--ink-2)]">
        <span class="label">AVG</span> {{ book.avg_vote_score }}
        <span class="text-[var(--ink-2)]"> · {{ book.vote_count }} votes</span>
      </div>
      <div v-else />

      <button
        @click="submitVote"
        :disabled="loading"
        class="btn-primary text-sm px-4 py-2"
      >
        {{ hasVoted ? 'Update vote' : 'Cast vote' }}
      </button>
    </div>

    <p v-if="voted" class="text-xs text-sage-500 text-right mt-2">✓ Vote saved</p>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useBooksStore } from '@/stores/books'

const props = defineProps({ book: Object, clubId: String })
const emit = defineEmits(['voted', 'view'])
const booksStore = useBooksStore()

const localScore = ref(props.book.my_vote ?? 50)
const loading = ref(false)
const voted = ref(false)

const hasVoted = computed(() => props.book.my_vote !== null)

const sliderBackground = computed(() => {
  const pct = localScore.value
  return {
    background: `linear-gradient(to right, var(--primary) 0%, var(--primary) ${pct}%, var(--border) ${pct}%, var(--border) 100%)`
  }
})

async function submitVote() {
  loading.value = true
  try {
    await booksStore.castVote(props.clubId, props.book.id, localScore.value)
    voted.value = true
    setTimeout(() => { voted.value = false }, 2000)
    emit('voted')
  } finally {
    loading.value = false
  }
}
</script>
