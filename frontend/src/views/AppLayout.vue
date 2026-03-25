<template>
  <div class="min-h-screen bg-app">
    <!-- Top Navbar -->
    <nav class="sticky top-0 z-30 bg-[var(--surface)] border-b border-app">
      <div class="max-w-6xl mx-auto px-6 h-16 flex items-center justify-between">
        <!-- Logo -->
        <RouterLink to="/" class="font-display text-2xl italic text-[var(--ink)] hover:text-terracotta-500 transition-colors">
          Litora
        </RouterLink>

        <!-- Right side -->
        <div class="flex items-center gap-2">
          <!-- Invitations bell -->
          <button
            v-if="pendingInvitations > 0"
            @click="showInvitations = true"
            class="relative btn-ghost"
          >
            <span class="label">Invitations</span>
            <span class="absolute -top-1 -right-1 w-5 h-5 bg-terracotta-500 text-cream-50 text-xs rounded-full flex items-center justify-center">
              {{ pendingInvitations }}
            </span>
          </button>

          <!-- Dark mode toggle -->
          <button @click="toggleDark()" class="btn-ghost p-2">
            <svg v-if="isDark" class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M12 3v1m0 16v1m9-9h-1M4 12H3m15.364-6.364l-.707.707M6.343 17.657l-.707.707M17.657 17.657l-.707-.707M6.343 6.343l-.707-.707M16 12a4 4 0 11-8 0 4 4 0 018 0z" />
            </svg>
            <svg v-else class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M20.354 15.354A9 9 0 018.646 3.646 9.003 9.003 0 0012 21a9.003 9.003 0 008.354-5.646z" />
            </svg>
          </button>

          <!-- User menu -->
          <div class="relative" ref="menuRef">
            <button @click="menuOpen = !menuOpen" class="btn-ghost flex items-center gap-2">
              <div class="w-7 h-7 rounded-full bg-terracotta-500/20 flex items-center justify-center">
                <span class="text-terracotta-500 text-xs font-medium uppercase">
                  {{ auth.user?.username?.[0] || '?' }}
                </span>
              </div>
              <span class="text-sm hidden sm:block">{{ auth.user?.username }}</span>
            </button>

            <div v-if="menuOpen" class="absolute right-0 top-full mt-2 w-48 card shadow-panel py-1 z-50">
              <RouterLink to="/" @click="menuOpen = false" class="block px-4 py-2 text-sm text-[var(--ink)] hover:bg-cream-200 dark:hover:bg-ink-700">
                Dashboard
              </RouterLink>
              <div class="rule my-1" />
              <button @click="handleLogout" class="w-full text-left px-4 py-2 text-sm text-[var(--ink-2)] hover:text-[var(--ink)] hover:bg-cream-200 dark:hover:bg-ink-700">
                Sign out
              </button>
            </div>
          </div>
        </div>
      </div>
    </nav>

    <!-- Main -->
    <main class="max-w-6xl mx-auto px-6 py-8">
      <RouterView />
    </main>

    <!-- Invitations panel -->
    <InvitationsPanel v-if="showInvitations" @close="showInvitations = false" @accepted="onInvitationAccepted" />
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { useDark, useToggle } from '@vueuse/core'
import { useAuthStore } from '@/stores/auth'
import { useClubsStore } from '@/stores/clubs'
import InvitationsPanel from '@/components/club/InvitationsPanel.vue'

const auth = useAuthStore()
const clubs = useClubsStore()
const router = useRouter()
const isDark = useDark()
const toggleDark = useToggle(isDark)

const menuOpen = ref(false)
const menuRef = ref(null)
const showInvitations = ref(false)
const pendingInvitations = ref(0)

async function checkInvitations() {
  try {
    const invites = await clubs.fetchMyInvitations()
    pendingInvitations.value = invites.length
  } catch {}
}

function handleLogout() {
  auth.logout()
  router.push('/login')
}

function onInvitationAccepted() {
  pendingInvitations.value = Math.max(0, pendingInvitations.value - 1)
  clubs.fetchClubs()
}

function handleClickOutside(e) {
  if (menuRef.value && !menuRef.value.contains(e.target)) menuOpen.value = false
}

onMounted(() => {
  checkInvitations()
  document.addEventListener('click', handleClickOutside)
})
onUnmounted(() => document.removeEventListener('click', handleClickOutside))
</script>
