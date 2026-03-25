<template>
  <div class="card-hover p-4 flex items-center gap-4 cursor-pointer" @click="$emit('click')">
    <!-- Cover -->
    <div class="w-12 h-16 flex-shrink-0">
      <img v-if="book.cover" :src="book.cover" :alt="book.title" class="w-full h-full object-cover rounded-book" />
      <div v-else class="w-full h-full bg-cream-300 dark:bg-ink-700" />
    </div>

    <!-- Info -->
    <div class="flex-1 min-w-0">
      <h4 class="font-display text-lg text-[var(--ink)] truncate">{{ book.title }}</h4>
      <p class="text-sm text-[var(--ink-2)]">{{ book.author }}</p>
      <div class="flex items-center gap-3 mt-1 flex-wrap">
        <span class="label text-xs">SUGGESTED BY {{ book.suggested_by?.username?.toUpperCase() }}</span>
        <a v-if="book.read_url" :href="book.read_url" target="_blank" @click.stop class="label text-xs text-terracotta-500 hover:underline">READ</a>
        <a v-if="book.buy_url" :href="book.buy_url" target="_blank" @click.stop class="label text-xs text-terracotta-500 hover:underline">BUY</a>
      </div>
    </div>

    <!-- Status & rating -->
    <div class="flex flex-col items-end gap-2 flex-shrink-0">
      <span :class="statusPill">{{ book.status.toUpperCase() }}</span>
      <div v-if="showRating && book.avg_rating" class="flex items-center gap-1">
        <StarRating :score="book.avg_rating" :small="true" />
        <span class="text-xs text-[var(--ink-2)]">{{ book.avg_rating?.toFixed(1) }}</span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import StarRating from '@/components/ui/StarRating.vue'

const props = defineProps({
  book: Object,
  showRating: { type: Boolean, default: false }
})
defineEmits(['click'])

const statusPill = computed(() => ({
  suggested: 'pill-suggested',
  voting: 'pill-voting',
  current: 'pill-current',
  finished: 'pill-finished',
  archived: 'pill-archived',
}[props.book.status] || 'pill-suggested'))
</script>
