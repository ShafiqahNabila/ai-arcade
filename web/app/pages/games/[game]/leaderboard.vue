<script setup lang="ts">
const route = useRoute()
const game = route.params.game as 'mystery' | 'kitchen' | 'quiz'
if (!['mystery', 'kitchen', 'quiz'].includes(game)) {
  throw createError({ statusCode: 404, statusMessage: 'No such game' })
}
</script>

<template>
  <section>
    <NuxtLink :to="`/games/${game}`">Back to the game</NuxtLink>
    <h1>Leaderboard</h1>
    <Leaderboard :game="game" />
  </section>
</template>
