<script setup lang="ts">
const { player, signOut } = useAuth()
</script>

<template>
  <div class="shell">
    <header class="topbar">
      <NuxtLink to="/" class="brand">AI <span>Arcade</span></NuxtLink>
      <nav v-if="player" class="who">
        <span class="name">{{ player.username }}</span>
        <span class="tag">{{ player.game_id }}</span>
        <NuxtLink to="/account" class="link">Account</NuxtLink>
        <button class="ghost" @click="signOut">Sign out</button>
      </nav>
    </header>
    <main class="page">
      <slot />
    </main>
  </div>
</template>
