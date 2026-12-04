<script setup lang="ts">
const kitchen = useKitchen()
</script>

<template>
  <section>
    <NuxtLink to="/">Back to games</NuxtLink>
    <h1>Fridge Wars</h1>
    <p>TODO: leftovers list, allergies, Cook button, progress lines from polling, served dish or refusal reason.</p>
    <Leaderboard game="kitchen" />
  </section>
</template>
