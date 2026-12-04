<script setup lang="ts">
const { player } = useAuth()
</script>

<template>
  <section>
    <h1>Pick a game</h1>
    <p class="muted">Welcome back, {{ player?.username }}. Each game has its own leaderboard.</p>
    <div class="picker">
      <article v-for="game in GAMES" :key="game.slug" class="card game-card" :class="game.slug">
        <h2>{{ game.name }}</h2>
        <p>{{ game.rules }}</p>
        <div class="row">
          <NuxtLink :to="`/games/${game.slug}`" class="button primary">Play</NuxtLink>
          <NuxtLink :to="`/games/${game.slug}/leaderboard`" class="button ghost">Leaderboard</NuxtLink>
        </div>
      </article>
    </div>
  </section>
</template>
