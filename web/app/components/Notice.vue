<script setup lang="ts">
defineProps<{ text: string; kind?: 'error' | 'info' | 'good' }>()
</script>

<template>
  <p v-if="text" class="notice" :class="kind || 'error'" role="status">{{ text }}</p>
</template>
