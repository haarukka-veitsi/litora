<template>
  <Teleport to="body">
    <div class="fixed inset-0 z-50 flex items-center justify-center p-4">
      <div class="panel-overlay" @click="$emit('close')" />
      <div class="card relative z-50 w-full max-w-lg p-6 max-h-[90vh] overflow-y-auto">
        <div class="flex justify-between items-center mb-6">
          <h2 class="font-display text-2xl text-[var(--ink)]">Suggest a book</h2>
          <button @click="$emit('close')" class="btn-ghost p-1 text-[var(--ink-2)]">✕</button>
        </div>

        <!-- Mode toggle -->
        <div class="flex gap-1 p-1 bg-cream-200 dark:bg-ink-700 rounded-pill mb-6">
          <button
            @click="mode = 'search'"
            :class="mode === 'search' ? 'bg-[var(--surface)] text-[var(--ink)] shadow-sm' : 'text-[var(--ink-2)]'"
            class="flex-1 py-2 rounded-pill text-sm font-medium transition-all"
          >
            Search Open Library
          </button>
          <button
            @click="mode = 'manual'"
            :class="mode === 'manual' ? 'bg-[var(--surface)] text-[var(--ink)] shadow-sm' : 'text-[var(--ink-2)]'"
            class="flex-1 py-2 rounded-pill text-sm font-medium transition-all"
          >
            Add manually
          </button>
        </div>

        <!-- Search mode -->
        <div v-if="mode === 'search'">
          <div class="flex gap-2 mb-4">
            <input v-model="searchQuery" type="text" class="input flex-1" placeholder="Search by title or author…" @keyup.enter="search" />
            <button @click="search" :disabled="searching" class="btn-primary px-4">
              {{ searching ? '…' : 'Search' }}
            </button>
          </div>

          <div v-if="searchResults.length" class="space-y-2 mb-4">
            <div
              v-for="r in searchResults"
              :key="r.open_library_id"
              @click="selectResult(r)"
              class="flex gap-3 p-3 rounded-card border cursor-pointer transition-colors"
              :class="selected?.open_library_id === r.open_library_id ? 'border-terracotta-500 bg-terracotta-500/5' : 'border-app hover:border-terracotta-500/50'"
            >
              <img v-if="r.cover_url" :src="r.cover_url" class="w-10 h-14 object-cover rounded-book flex-shrink-0" />
              <div v-else class="w-10 h-14 bg-cream-300 dark:bg-ink-700 flex-shrink-0" />
              <div>
                <p class="font-medium text-sm text-[var(--ink)]">{{ r.title }}</p>
                <p class="text-xs text-[var(--ink-2)]">{{ r.author }}</p>
                <p v-if="r.published_date" class="label text-xs mt-0.5">{{ r.published_date }}</p>
              </div>
            </div>
          </div>

          <div v-if="selected" class="space-y-3 mt-4">
            <div class="rule" />
            <p class="label text-xs">ADD OPTIONAL LINKS</p>
            <input v-model="form.read_url" type="url" class="input" placeholder="Where to read (URL)" />
            <input v-model="form.buy_url" type="url" class="input" placeholder="Where to buy (URL)" />
          </div>
        </div>

        <!-- Manual mode -->
        <div v-if="mode === 'manual'" class="space-y-4">
          <div>
            <label class="label block mb-2">Title *</label>
            <input v-model="form.title" type="text" required class="input" />
          </div>
          <div>
            <label class="label block mb-2">Author *</label>
            <input v-model="form.author" type="text" required class="input" />
          </div>
          <div>
            <label class="label block mb-2">Description</label>
            <textarea v-model="form.description" class="textarea" rows="3" />
          </div>
          <div class="grid grid-cols-2 gap-3">
            <div>
              <label class="label block mb-2">Pages</label>
              <input v-model.number="form.pages" type="number" class="input" placeholder="300" />
            </div>
            <div>
              <label class="label block mb-2">Published</label>
              <input v-model="form.published_date" type="text" class="input" placeholder="2023" />
            </div>
          </div>
          <div>
            <label class="label block mb-2">ISBN</label>
            <input v-model="form.isbn" type="text" class="input" />
          </div>
          <div>
            <label class="label block mb-2">Cover image</label>
            <input @change="onCoverUpload" type="file" accept="image/*" class="text-sm text-[var(--ink-2)]" />
          </div>
          <div>
            <label class="label block mb-2">Cover URL (alternative)</label>
            <input v-model="form.cover_url" type="url" class="input" placeholder="https://..." />
          </div>
          <div>
            <label class="label block mb-2">Where to read</label>
            <input v-model="form.read_url" type="url" class="input" />
          </div>
          <div>
            <label class="label block mb-2">Where to buy</label>
            <input v-model="form.buy_url" type="url" class="input" />
          </div>
        </div>

        <p v-if="error" class="text-sm text-red-500 mt-3">{{ error }}</p>

        <div class="flex gap-3 mt-6">
          <button
            @click="handleAdd"
            :disabled="loading || (mode === 'search' && !selected)"
            class="btn-primary flex-1 flex justify-center disabled:opacity-40 disabled:cursor-not-allowed"
          >
            {{ loading ? 'Adding…' : 'Add suggestion' }}
          </button>
          <button @click="$emit('close')" class="btn-secondary">Cancel</button>
        </div>
      </div>
    </div>
  </Teleport>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useBooksStore } from '@/stores/books'

const props = defineProps({ clubId: String })
const emit = defineEmits(['close', 'added'])
const booksStore = useBooksStore()

const mode = ref('search')
const searchQuery = ref('')
const searchResults = ref([])
const selected = ref(null)
const searching = ref(false)
const loading = ref(false)
const error = ref('')

const form = reactive({
  title: '', author: '', description: '',
  pages: null, published_date: '', isbn: '',
  cover_url: '', cover_image: null,
  read_url: '', buy_url: '',
  source: 'manual',
  open_library_id: '',
})

async function search() {
  if (!searchQuery.value.trim()) return
  searching.value = true
  searchResults.value = await booksStore.searchOpenLibrary(searchQuery.value)
  searching.value = false
}

function selectResult(r) {
  selected.value = r
  Object.assign(form, {
    title: r.title, author: r.author,
    isbn: r.isbn, pages: r.pages,
    published_date: r.published_date,
    cover_url: r.cover_url,
    open_library_id: r.open_library_id,
    source: 'open_library',
  })
}

function onCoverUpload(e) {
  form.cover_image = e.target.files[0] || null
}

async function handleAdd() {
  if (mode.value === 'manual' && (!form.title || !form.author)) {
    error.value = 'Title and author are required.'
    return
  }
  loading.value = true
  error.value = ''
  try {
    await booksStore.createBook(props.clubId, form)
    emit('added')
    emit('close')
  } catch (e) {
    error.value = e.response?.data?.detail || 'Could not add book.'
  } finally {
    loading.value = false
  }
}
</script>
