import { defineStore } from 'pinia'
import { ref } from 'vue'
import api from '@/composables/useApi'

export const useBooksStore = defineStore('books', () => {
  const books = ref([])
  const votingSession = ref(null)
  const loading = ref(false)

  async function fetchBooks(clubId, status = null) {
    loading.value = true
    try {
      const params = status ? { status } : {}
      const { data } = await api.get(`/books/${clubId}/books/`, { params })
      books.value = data.results || data
      return books.value
    } finally {
      loading.value = false
    }
  }

  async function createBook(clubId, payload) {
    const formData = new FormData()
    Object.entries(payload).forEach(([k, v]) => {
      if (v !== null && v !== undefined && v !== '') formData.append(k, v)
    })
    const { data } = await api.post(`/books/${clubId}/books/`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
    books.value.unshift(data)
    return data
  }

  async function updateBook(clubId, bookId, payload) {
    const { data } = await api.patch(`/books/${clubId}/books/${bookId}/`, payload)
    const idx = books.value.findIndex(b => b.id === bookId)
    if (idx !== -1) books.value[idx] = data
    return data
  }

  async function deleteBook(clubId, bookId) {
    await api.delete(`/books/${clubId}/books/${bookId}/`)
    books.value = books.value.filter(b => b.id !== bookId)
  }

  async function markFinished(clubId, bookId) {
    const { data } = await api.post(`/books/${clubId}/books/${bookId}/finish/`)
    const idx = books.value.findIndex(b => b.id === bookId)
    if (idx !== -1) books.value[idx] = data
    return data
  }

  async function fetchVotingSession(clubId) {
    try {
      const { data } = await api.get(`/books/${clubId}/voting-session/`)
      votingSession.value = data
      return data
    } catch (e) {
      if (e.response?.status === 404) votingSession.value = null
      return null
    }
  }

  async function openVotingSession(clubId) {
    const { data } = await api.post(`/books/${clubId}/voting-session/`)
    votingSession.value = data
    await fetchBooks(clubId)
    return data
  }

  async function closeVotingSession(clubId) {
    const { data } = await api.delete(`/books/${clubId}/voting-session/`)
    votingSession.value = data
    await fetchBooks(clubId)
    return data
  }

  async function castVote(clubId, bookId, score) {
    const { data } = await api.post(`/books/${clubId}/books/${bookId}/vote/`, { score })
    const idx = books.value.findIndex(b => b.id === bookId)
    if (idx !== -1) {
      books.value[idx].my_vote = score
    }
    return data
  }

  async function fetchRatings(clubId, bookId) {
    const { data } = await api.get(`/books/${clubId}/books/${bookId}/ratings/`)
    return data.results || data
  }

  async function rateBook(clubId, bookId, score, review = '') {
    const { data } = await api.post(`/books/${clubId}/books/${bookId}/ratings/`, { score, review })
    const idx = books.value.findIndex(b => b.id === bookId)
    if (idx !== -1) books.value[idx].avg_rating = data.book?.avg_rating ?? books.value[idx].avg_rating
    return data
  }

  async function searchOpenLibrary(query) {
    const { data } = await api.get('/books/search/open-library/', { params: { q: query } })
    return data.results
  }

  return {
    books, votingSession, loading,
    fetchBooks, createBook, updateBook, deleteBook, markFinished,
    fetchVotingSession, openVotingSession, closeVotingSession,
    castVote, fetchRatings, rateBook,
    searchOpenLibrary,
  }
})
