<script setup lang="ts">
const quiz = useQuiz()
</script>

<template>
  <section>
    <NuxtLink to="/">Back to games</NuxtLink>
    <h1>Quiz Showdown</h1>
    <p>TODO: topic picker, question with four answer buttons, countdown (display only, the server owns the clock), panel answers, scoreboard.</p>
    <Leaderboard game="quiz" />
  </section>
</template>
