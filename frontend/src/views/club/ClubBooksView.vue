<template>
  <div>
    <!-- Admin: voting session controls -->
    <div v-if="isAdmin" class="flex items-center justify-between mb-6">
      <div>
        <span v-if="booksStore.votingSession?.status === 'open'" class="pill-voting">
          ● Voting open
        </span>
      </div>
      <div class="flex gap-2">
        <button
          v-if="!booksStore.votingSession || booksStore.votingSession?.status === 'closed'"
          @click="openVoting"
          :disabled="!hasSuggested"
          class="btn-secondary text-sm disabled:opacity-40 disabled:cursor-not-allowed"
        >
          Open Voting
        </button>
        <button
          v-if="booksStore.votingSession?.status === 'open'"
          @click="closeVoting"
          class="btn-primary text-sm"
        >
          Close & Pick Winner
        </button>
        <button @click="showAddBook = true" class="btn-primary text-sm">
          + Suggest Book
        </button>
      </div>
    </div>

    <div v-else class="flex justify-end mb-6">
      <button @click="showAddBook = true" class="btn-primary text-sm">+ Suggest Book</button>
    </div>

    <!-- Currently reading hero -->
    <div v-if="currentBook" class="card mb-10 overflow-hidden">
      <div class="flex flex-col sm:flex-row">
        <div class="sm:w-40 flex-shrink-0">
          <img
            v-if="currentBook.cover"
            :src="currentBook.cover"
            :alt="currentBook.title"
            class="w-full h-56 sm:h-full object-cover rounded-book"
          />
          <div v-else class="w-full h-56 sm:h-full bg-cream-300 dark:bg-ink-700 flex items-center justify-center">
            <span class="label text-[var(--ink-2)]">NO COVER</span>
          </div>
        </div>
        <div class="p-6 flex-1">
          <p class="label text-terracotta-500 mb-3">CURRENTLY READING</p>
          <h2 class="font-display text-display-xs text-[var(--ink)] mb-1">{{ currentBook.title }}</h2>
          <p class="text-[var(--ink-2)] mb-4">{{ currentBook.author }}</p>
          <div class="flex items-center gap-4 flex-wrap">
            <StarRating v-if="currentBook.avg_rating" :score="currentBook.avg_rating" />
            <span v-if="currentBook.avg_rating" class="label">{{ currentBook.avg_rating?.toFixed(1) }} AVG</span>
            <a v-if="currentBook.read_url" :href="currentBook.read_url" target="_blank" class="label text-terracotta-500 hover:underline">READ ONLINE</a>
            <a v-if="currentBook.buy_url" :href="currentBook.buy_url" target="_blank" class="label text-terracotta-500 hover:underline">BUY</a>
          </div>
          <div class="mt-4 flex gap-2">
            <button @click="openBookPanel(currentBook)" class="btn-ghost text-sm p-0 text-[var(--ink-2)]">View details →</button>
            <button v-if="isAdmin" @click="markFinished(currentBook)" class="btn-secondary text-sm ml-4">Mark as Finished</button>
          </div>
        </div>
      </div>
    </div>

    <!-- Voting section -->
    <div v-if="booksStore.votingSession?.status === 'open'" class="mb-10">
      <div class="flex items-center gap-4 mb-4">
        <h2 class="font-display text-display-xs text-[var(--ink)]">Vote for next book</h2>
        <div class="rule flex-1" />
      </div>
      <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
        <VoteCard
          v-for="book in votingBooks"
          :key="book.id"
          :book="book"
          :club-id="club.id"
          @voted="refreshBooks"
          @view="openBookPanel"
        />
      </div>
    </div>

    <!-- Suggested books -->
    <div v-if="suggestedBooks.length" class="mb-10">
      <div class="flex items-center gap-4 mb-4">
        <h2 class="font-display text-display-xs text-[var(--ink)]">Suggestions</h2>
        <div class="rule flex-1" />
      </div>
      <div class="space-y-3">
        <BookListItem
          v-for="book in suggestedBooks"
          :key="book.id"
          :book="book"
          @click="openBookPanel(book)"
        />
      </div>
    </div>

    <!-- Finished books -->
    <div v-if="finishedBooks.length" class="mb-10">
      <div class="flex items-center gap-4 mb-4">
        <h2 class="font-display text-display-xs text-[var(--ink)]">Read</h2>
        <div class="rule flex-1" />
      </div>
      <div class="space-y-3">
        <BookListItem
          v-for="book in finishedBooks"
          :key="book.id"
          :book="book"
          show-rating
          @click="openBookPanel(book)"
        />
      </div>
    </div>

    <!-- Archived -->
    <div v-if="archivedBooks.length">
      <button @click="showArchived = !showArchived" class="label text-[var(--ink-2)] hover:text-[var(--ink)] flex items-center gap-2 mb-4">
        {{ showArchived ? '▼' : '▶' }} ARCHIVED ({{ archivedBooks.length }})
      </button>
      <div v-if="showArchived" class="space-y-3 opacity-60">
        <BookListItem
          v-for="book in archivedBooks"
          :key="book.id"
          :book="book"
          @click="openBookPanel(book)"
        />
      </div>
    </div>

    <!-- Empty -->
    <div v-if="!booksStore.books.length" class="text-center py-16">
      <p class="font-display text-4xl italic text-[var(--ink-2)] mb-3">No books yet</p>
      <p class="text-sm text-[var(--ink-2)] mb-6">Be the first to suggest a book for the club</p>
      <button @click="showAddBook = true" class="btn-primary">Suggest a book</button>
    </div>

    <!-- Add book modal -->
    <AddBookModal v-if="showAddBook" :club-id="club.id" @close="showAddBook = false" @added="refreshBooks" />

    <!-- Book side panel -->
    <BookPanel v-if="selectedBook" :book="selectedBook" :club-id="club.id" :is-admin="isAdmin" @close="selectedBook = null" @updated="refreshBooks" />
  </div>
</template>

<script setup>
import { ref, computed, inject } from 'vue'
import { useBooksStore } from '@/stores/books'
import BookListItem from '@/components/book/BookListItem.vue'
import VoteCard from '@/components/book/VoteCard.vue'
import BookPanel from '@/components/book/BookPanel.vue'
import AddBookModal from '@/components/book/AddBookModal.vue'
import StarRating from '@/components/ui/StarRating.vue'

const club = inject('club')
const isAdmin = inject('isAdmin')
const booksStore = useBooksStore()

const showAddBook = ref(false)
const selectedBook = ref(null)
const showArchived = ref(false)

const currentBook = computed(() => booksStore.books.find(b => b.status === 'current'))
const votingBooks = computed(() => booksStore.books.filter(b => b.status === 'voting'))
const suggestedBooks = computed(() => booksStore.books.filter(b => b.status === 'suggested'))
const finishedBooks = computed(() => booksStore.books.filter(b => b.status === 'finished'))
const archivedBooks = computed(() => booksStore.books.filter(b => b.status === 'archived'))
const hasSuggested = computed(() => suggestedBooks.value.length > 0)

function openBookPanel(book) { selectedBook.value = book }

async function refreshBooks() {
  await booksStore.fetchBooks(club.value.id)
  await booksStore.fetchVotingSession(club.value.id)
}

async function openVoting() {
  await booksStore.openVotingSession(club.value.id)
}

async function closeVoting() {
  await booksStore.closeVotingSession(club.value.id)
}

async function markFinished(book) {
  await booksStore.markFinished(club.value.id, book.id)
  await refreshBooks()
}
</script>
