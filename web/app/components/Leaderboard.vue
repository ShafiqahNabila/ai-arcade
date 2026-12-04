<script setup lang="ts">
const props = defineProps<{ game: 'mystery' | 'kitchen' | 'quiz' }>()
const board = useLeaderboard(props.game)
</script>

<template>
  <div>
    <h2>Top 10</h2>
    <p>TODO: rank, username, Game ID (never email), plus "Your rank" row.</p>
  </div>
</template>
