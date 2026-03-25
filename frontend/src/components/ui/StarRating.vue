<template>
  <div class="flex gap-0.5">
    <span
      v-for="i in 5"
      :key="i"
      :class="[
        small ? 'text-sm' : 'text-base',
        i <= Math.round(score) ? 'text-terracotta-500' : 'text-[var(--border)]'
      ]"
    >★</span>
  </div>
</template>

<script setup>
defineProps({
  score: { type: Number, default: 0 },
  small: { type: Boolean, default: false }
})
</script>
