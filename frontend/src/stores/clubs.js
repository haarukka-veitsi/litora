import { defineStore } from 'pinia'
import { ref } from 'vue'
import api from '@/composables/useApi'

export const useClubsStore = defineStore('clubs', () => {
  const clubs = ref([])
  const currentClub = ref(null)
  const loading = ref(false)

  async function fetchClubs() {
    loading.value = true
    try {
      const { data } = await api.get('/clubs/')
      clubs.value = data.results || data
    } finally {
      loading.value = false
    }
  }

  async function fetchClub(id) {
    loading.value = true
    try {
      const { data } = await api.get(`/clubs/${id}/`)
      currentClub.value = data
      return data
    } finally {
      loading.value = false
    }
  }

  async function createClub(payload) {
    const { data } = await api.post('/clubs/', payload)
    clubs.value.unshift(data)
    return data
  }

  async function updateClub(id, payload) {
    const { data } = await api.patch(`/clubs/${id}/`, payload)
    const idx = clubs.value.findIndex(c => c.id === id)
    if (idx !== -1) clubs.value[idx] = data
    currentClub.value = data
    return data
  }

  async function inviteMember(clubId, email) {
    const { data } = await api.post(`/clubs/${clubId}/invite/`, { email })
    return data
  }

  async function fetchMembers(clubId) {
    const { data } = await api.get(`/clubs/${clubId}/members/`)
    return data.results || data
  }

  async function fetchMyInvitations() {
    const { data } = await api.get('/clubs/invitations/mine/')
    return data.results || data
  }

  async function acceptInvitation(token) {
    const { data } = await api.post(`/clubs/invitations/${token}/accept/`)
    clubs.value.unshift(data)
    return data
  }

  async function declineInvitation(token) {
    await api.post(`/clubs/invitations/${token}/decline/`)
  }

  async function leaveClub(clubId) {
    await api.post(`/clubs/${clubId}/leave/`)
    clubs.value = clubs.value.filter(c => c.id !== clubId)
  }

  return {
    clubs, currentClub, loading,
    fetchClubs, fetchClub, createClub, updateClub,
    inviteMember, fetchMembers,
    fetchMyInvitations, acceptInvitation, declineInvitation,
    leaveClub,
  }
})
