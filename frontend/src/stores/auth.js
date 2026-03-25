import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import axios from 'axios'

export const useAuthStore = defineStore('auth', () => {
  const accessToken = ref(localStorage.getItem('access_token') || null)
  const refreshToken = ref(localStorage.getItem('refresh_token') || null)
  const user = ref(JSON.parse(localStorage.getItem('user') || 'null'))

  const isAuthenticated = computed(() => !!accessToken.value)

  function setTokens(access, refresh) {
    accessToken.value = access
    refreshToken.value = refresh
    localStorage.setItem('access_token', access)
    localStorage.setItem('refresh_token', refresh)
  }

  function setUser(userData) {
    user.value = userData
    localStorage.setItem('user', JSON.stringify(userData))
  }

  async function login(email, password) {
    const { data } = await axios.post('/api/auth/login/', { email, password })
    setTokens(data.access, data.refresh)
    setUser(data.user)
  }

  async function register(email, username, password1, password2) {
    const { data } = await axios.post('/api/auth/registration/', {
      email, username, password1, password2
    })
    setTokens(data.access, data.refresh)
    setUser(data.user)
  }

  async function refresh() {
    const { data } = await axios.post('/api/auth/token/refresh/', {
      refresh: refreshToken.value
    })
    accessToken.value = data.access
    localStorage.setItem('access_token', data.access)
  }

  async function fetchMe() {
    const { data } = await axios.get('/api/users/me/', {
      headers: { Authorization: `Bearer ${accessToken.value}` }
    })
    setUser(data)
  }

  function logout() {
    accessToken.value = null
    refreshToken.value = null
    user.value = null
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
    localStorage.removeItem('user')
  }

  return { accessToken, refreshToken, user, isAuthenticated, login, register, refresh, fetchMe, logout }
})
