<template>
  <div :class="{ dark: isDark }">
    <RouterView />
  </div>
</template>

<script setup>
import { useDark } from '@vueuse/core'
const isDark = useDark()
</script>
