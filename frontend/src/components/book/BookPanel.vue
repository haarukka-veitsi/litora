<template>
  <Teleport to="body">
    <!-- Overlay -->
    <div class="panel-overlay" @click="$emit('close')" />

    <!-- Panel -->
    <div class="panel" style="transform: translateX(0); transition: transform 300ms ease-out;">
      <!-- Cover (full width, no radius) -->
      <div class="relative h-64 bg-cream-300 dark:bg-ink-700">
        <img
          v-if="book.cover"
          :src="book.cover"
          :alt="book.title"
          class="w-full h-full object-cover rounded-book"
        />
        <button
          @click="$emit('close')"
          class="absolute top-4 right-4 w-8 h-8 bg-[var(--surface)] rounded-full flex items-center justify-center text-[var(--ink)] hover:bg-cream-300 dark:hover:bg-ink-700 transition-colors"
        >
          ✕
        </button>
      </div>

      <div class="p-6">
        <!-- Status -->
        <span :class="statusPill" class="mb-4 inline-flex">{{ book.status.replace('_', ' ').toUpperCase() }}</span>

        <!-- Title & author -->
        <h2 class="font-display text-3xl text-[var(--ink)] leading-tight mt-2">{{ book.title }}</h2>
        <p class="text-[var(--ink-2)] mt-1 text-lg">{{ book.author }}</p>

        <div class="rule my-4" />

        <!-- Metadata rows -->
        <div class="space-y-2">
          <div v-if="book.isbn" class="flex justify-between">
            <span class="label">ISBN</span>
            <span class="text-sm text-[var(--ink)]">{{ book.isbn }}</span>
          </div>
          <div v-if="book.pages" class="flex justify-between">
            <span class="label">PAGES</span>
            <span class="text-sm text-[var(--ink)]">{{ book.pages }}</span>
          </div>
          <div v-if="book.published_date" class="flex justify-between">
            <span class="label">PUBLISHED</span>
            <span class="text-sm text-[var(--ink)]">{{ book.published_date }}</span>
          </div>
          <div v-if="book.suggested_by" class="flex justify-between">
            <span class="label">SUGGESTED BY</span>
            <span class="text-sm text-[var(--ink)]">{{ book.suggested_by.username }}</span>
          </div>
          <div v-if="book.avg_rating" class="flex justify-between items-center">
            <span class="label">CLUB RATING</span>
            <div class="flex items-center gap-2">
              <StarRating :score="book.avg_rating" :small="true" />
              <span class="text-sm text-[var(--ink)]">{{ book.avg_rating?.toFixed(1) }}</span>
            </div>
          </div>
        </div>

        <!-- Links -->
        <div v-if="book.read_url || book.buy_url" class="flex gap-3 mt-4">
          <a v-if="book.read_url" :href="book.read_url" target="_blank" class="btn-secondary text-sm flex-1 text-center">Read online</a>
          <a v-if="book.buy_url" :href="book.buy_url" target="_blank" class="btn-secondary text-sm flex-1 text-center">Buy</a>
        </div>

        <!-- Description -->
        <div v-if="book.description" class="mt-6">
          <div class="rule mb-4" />
          <p class="text-sm text-[var(--ink-2)] leading-relaxed">{{ book.description }}</p>
        </div>

        <!-- Ratings section (finished books) -->
        <div v-if="book.status === 'finished'" class="mt-6">
          <div class="rule mb-4" />
          <p class="label mb-4">RATINGS</p>

          <!-- My rating -->
          <div v-if="!myRating" class="mb-4">
            <p class="text-sm text-[var(--ink-2)] mb-3">Leave your rating</p>
            <div class="flex gap-1 mb-3">
              <button
                v-for="star in 5"
                :key="star"
                @click="ratingScore = star"
                class="text-2xl transition-transform hover:scale-110"
              >
                {{ star <= ratingScore ? '★' : '☆' }}
              </button>
            </div>
            <textarea v-model="ratingReview" class="textarea text-sm" rows="2" placeholder="Optional review…" />
            <button @click="submitRating" :disabled="!ratingScore || ratingLoading" class="btn-primary text-sm mt-2">
              {{ ratingLoading ? 'Saving…' : 'Submit rating' }}
            </button>
          </div>

          <!-- All ratings -->
          <div class="space-y-3 mt-4">
            <div v-for="r in ratings" :key="r.id" class="border-b border-app pb-3 last:border-0">
              <div class="flex justify-between items-center">
                <span class="text-sm font-medium text-[var(--ink)]">{{ r.user.username }}</span>
                <div class="flex">
                  <span v-for="s in 5" :key="s" class="text-sm" :class="s <= r.score ? 'text-terracotta-500' : 'text-[var(--border)]'">★</span>
                </div>
              </div>
              <p v-if="r.review" class="text-xs text-[var(--ink-2)] mt-1">{{ r.review }}</p>
            </div>
          </div>
        </div>

        <!-- Admin: archived book re-suggest -->
        <div v-if="isAdmin && book.status === 'archived'" class="mt-6">
          <div class="rule mb-4" />
          <p class="text-sm text-[var(--ink-2)] mb-3">This book was archived. Re-add it as a suggestion?</p>
          <button @click="resuggest" class="btn-secondary text-sm">Re-suggest this book</button>
        </div>
      </div>
    </div>
  </Teleport>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useBooksStore } from '@/stores/books'
import api from '@/composables/useApi'
import StarRating from '@/components/ui/StarRating.vue'

const props = defineProps({ book: Object, clubId: String, isAdmin: Boolean })
const emit = defineEmits(['close', 'updated'])
const booksStore = useBooksStore()

const ratings = ref([])
const myRating = ref(null)
const ratingScore = ref(0)
const ratingReview = ref('')
const ratingLoading = ref(false)

const statusPill = computed(() => ({
  suggested: 'pill-suggested',
  voting: 'pill-voting',
  current: 'pill-current',
  finished: 'pill-finished',
  archived: 'pill-archived',
}[props.book.status] || 'pill-suggested'))

async function loadRatings() {
  if (props.book.status !== 'finished') return
  try {
    const data = await booksStore.fetchRatings(props.clubId, props.book.id)
    ratings.value = data
  } catch {}
}

async function submitRating() {
  ratingLoading.value = true
  try {
    await booksStore.rateBook(props.clubId, props.book.id, ratingScore.value, ratingReview.value)
    await loadRatings()
    emit('updated')
  } finally {
    ratingLoading.value = false
  }
}

async function resuggest() {
  await api.patch(`/books/${props.clubId}/books/${props.book.id}/`, { status: 'suggested' })
  emit('updated')
  emit('close')
}

onMounted(loadRatings)
</script>
