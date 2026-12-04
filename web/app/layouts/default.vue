<script setup lang="ts">
const { player, signOut } = useAuth()
</script>

<template>
  <div>
    <header>
      <NuxtLink to="/">AI Arcade</NuxtLink>
      <span v-if="player">{{ player.username }} ({{ player.game_id }})</span>
      <button v-if="player" @click="signOut">Sign out</button>
    </header>
    <main>
      <slot />
    </main>
  </div>
</template>
