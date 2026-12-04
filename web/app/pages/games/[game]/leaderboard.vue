<script setup lang="ts">
const route = useRoute()
const game = route.params.game as GameName
const info = GAMES.find((item) => item.slug === game)
if (!info) throw createError({ statusCode: 404, statusMessage: 'No such game' })
</script>

<template>
  <section class="stack">
    <div class="row between">
      <NuxtLink :to="`/games/${game}`" class="back">← Back to {{ info?.name }}</NuxtLink>
      <NuxtLink to="/" class="back">All games</NuxtLink>
    </div>
    <h1>{{ info?.name }}</h1>
    <Leaderboard :game="game" />
  </section>
</template>
