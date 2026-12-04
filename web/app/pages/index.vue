<script setup lang="ts">
const GAMES = [
  { slug: 'mystery', name: 'Midnight Mansion', rules: 'YOUR_ONE_LINE_RULES' },
  { slug: 'kitchen', name: 'Fridge Wars', rules: 'YOUR_ONE_LINE_RULES' },
  { slug: 'quiz', name: 'Quiz Showdown', rules: 'YOUR_ONE_LINE_RULES' },
]
</script>

<template>
  <section>
    <h1>Pick a game</h1>
    <article v-for="game in GAMES" :key="game.slug">
      <h2>{{ game.name }}</h2>
      <p>{{ game.rules }}</p>
      <NuxtLink :to="`/games/${game.slug}`">Play</NuxtLink>
      <NuxtLink :to="`/games/${game.slug}/leaderboard`">Leaderboard</NuxtLink>
    </article>
  </section>
</template>
