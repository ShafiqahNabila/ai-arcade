<script setup lang="ts">
const props = defineProps<{ game: GameName }>()
const board = ref<any>(null)
const error = ref('')
const loading = ref(false)

async function refresh() {
  loading.value = true
  error.value = ''
  try {
    board.value = await useLeaderboard(props.game).load()
  } catch (e: any) {
    error.value = toApiError(e).message
  } finally {
    loading.value = false
  }
}

const youOutsideTop = computed(() => {
  const you = board.value?.you
  return you && !board.value.top.some((row: any) => row.game_id === you.game_id)
})

onMounted(refresh)
defineExpose({ refresh })
</script>

<template>
  <section class="card board">
    <div class="row between">
      <h2>Leaderboard</h2>
      <button class="ghost small" :disabled="loading" @click="refresh">{{ loading ? 'Loading…' : 'Refresh' }}</button>
    </div>
    <Notice :text="error" />
    <template v-if="board">
      <p class="muted small">{{ board.rule }}</p>
      <p v-if="!board.top.length" class="muted">No finished games yet. Be the first!</p>
      <table v-else>
        <thead>
          <tr>
            <th>#</th>
            <th>Player</th>
            <th>Game ID</th>
            <th v-for="column in board.columns" :key="column" class="num">{{ column }}</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="row in board.top" :key="row.game_id" :class="{ mine: board.you && row.game_id === board.you.game_id }">
            <td>{{ row.rank }}</td>
            <td>{{ row.username }}</td>
            <td class="mono">{{ row.game_id }}</td>
            <td v-for="(value, i) in row.values" :key="i" class="num">{{ value }}</td>
          </tr>
          <tr v-if="youOutsideTop" class="mine gap">
            <td>{{ board.you.rank }}</td>
            <td>{{ board.you.username }} (you)</td>
            <td class="mono">{{ board.you.game_id }}</td>
            <td v-for="(value, i) in board.you.values" :key="i" class="num">{{ value }}</td>
          </tr>
        </tbody>
      </table>
      <p v-if="!board.you" class="muted small">You are not on this board yet.</p>
    </template>
  </section>
</template>
