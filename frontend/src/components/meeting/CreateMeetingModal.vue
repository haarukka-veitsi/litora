<template>
  <Teleport to="body">
    <div class="fixed inset-0 z-50 flex items-center justify-center p-4">
      <div class="panel-overlay" @click="$emit('close')" />
      <div class="card relative z-50 w-full max-w-md p-6 max-h-[90vh] overflow-y-auto">
        <div class="flex justify-between items-center mb-6">
          <h2 class="font-display text-2xl text-[var(--ink)]">Schedule a meeting</h2>
          <button @click="$emit('close')" class="btn-ghost p-1 text-[var(--ink-2)]">✕</button>
        </div>

        <form @submit.prevent="handleCreate" class="space-y-4">
          <div>
            <label class="label block mb-2">Title *</label>
            <input v-model="form.title" required class="input" placeholder="Monthly meeting" />
          </div>

          <div>
            <label class="label block mb-2">Date & time *</label>
            <input v-model="form.scheduled_at" type="datetime-local" required class="input" />
          </div>

          <div>
            <label class="label block mb-2">Type</label>
            <div class="flex gap-2">
              <button
                type="button"
                @click="form.type = 'online'"
                :class="form.type === 'online' ? 'btn-primary' : 'btn-secondary'"
                class="flex-1 text-sm py-2"
              >Online</button>
              <button
                type="button"
                @click="form.type = 'offline'"
                :class="form.type === 'offline' ? 'btn-primary' : 'btn-secondary'"
                class="flex-1 text-sm py-2"
              >In person</button>
            </div>
          </div>

          <div>
            <label class="label block mb-2">{{ form.type === 'online' ? 'Meeting link' : 'Location / address' }}</label>
            <input v-model="form.location" class="input" :placeholder="form.type === 'online' ? 'https://meet.google.com/...' : '123 Book St, Reading Town'" />
          </div>

          <div>
            <label class="label block mb-2">Link to book <span class="normal-case font-normal text-[var(--ink-2)]">(optional)</span></label>
            <select v-model="form.book_id" class="input">
              <option :value="null">No book linked</option>
              <option v-for="b in linkableBooks" :key="b.id" :value="b.id">
                {{ b.title }} ({{ b.status }})
              </option>
            </select>
          </div>

          <div>
            <label class="label block mb-2">Description</label>
            <textarea v-model="form.description" class="textarea" rows="2" placeholder="What will we discuss?" />
          </div>

          <p v-if="error" class="text-sm text-red-500">{{ error }}</p>

          <div class="flex gap-3 pt-2">
            <button type="submit" :disabled="loading" class="btn-primary flex-1 flex justify-center">
              {{ loading ? 'Scheduling…' : 'Schedule meeting' }}
            </button>
            <button type="button" @click="$emit('close')" class="btn-secondary">Cancel</button>
          </div>
        </form>
      </div>
    </div>
  </Teleport>
</template>

<script setup>
import { ref, reactive, computed } from 'vue'
import { useBooksStore } from '@/stores/books'
import api from '@/composables/useApi'

const props = defineProps({ clubId: String })
const emit = defineEmits(['close', 'created'])
const booksStore = useBooksStore()

const loading = ref(false)
const error = ref('')
const form = reactive({
  title: '',
  scheduled_at: '',
  type: 'online',
  location: '',
  description: '',
  book_id: null,
})

const linkableBooks = computed(() =>
  booksStore.books.filter(b => ['current', 'finished'].includes(b.status))
)

async function handleCreate() {
  loading.value = true
  error.value = ''
  try {
    await api.post(`/meetings/${props.clubId}/meetings/`, form)
    emit('created')
    emit('close')
  } catch (e) {
    error.value = e.response?.data?.detail || 'Could not schedule meeting.'
  } finally {
    loading.value = false
  }
}
</script>
