<script setup lang="ts">
const props = defineProps<{ checks: { label: string; ok: boolean }[] }>()
</script>

<template>
  <ul class="rules">
    <li v-for="check in props.checks" :key="check.label" :class="{ ok: check.ok }">
      <span class="mark">{{ check.ok ? '✓' : '○' }}</span>{{ check.label }}
    </li>
  </ul>
</template>
