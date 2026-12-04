<script setup lang="ts">
const mystery = useMystery()
</script>

<template>
  <section>
    <NuxtLink to="/">Back to games</NuxtLink>
    <h1>Midnight Mansion</h1>
    <p>TODO: suspects, rooms, question box (max length), streamed replies, clues found, questions left, accuse + "Are you sure?".</p>
    <Leaderboard game="mystery" />
  </section>
</template>
