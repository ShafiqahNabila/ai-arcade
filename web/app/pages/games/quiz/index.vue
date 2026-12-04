<script setup lang="ts">
const KEY = 'arcade.quiz'
const PANEL: Record<string, string> = { rookie: 'Rookie Ray', professor: 'Professor Penelope', joker: 'Jolly Jo' }
const quiz = useQuiz()
const game = ref<any>(null)
const topic = ref('general knowledge')
const seconds = ref(0)
const error = ref('')
const busy = ref(false)
const board = ref<any>(null)
let ticker: ReturnType<typeof setInterval> | null = null

const last = computed(() => game.value?.history?.at(-1) ?? null)
const asking = computed(() => game.value?.state === 'asking')

function label(who: string) {
  return who === game.value?.you ? 'You' : PANEL[who] ?? who
}

function stopClock() {
  if (ticker) clearInterval(ticker)
  ticker = null
}

watch(game, () => {
  stopClock()
  if (asking.value) {
    seconds.value = game.value.seconds_left ?? 0
    ticker = setInterval(() => {
      if (seconds.value > 0) seconds.value -= 1
    }, 1000)
  }
})

async function run(action: () => Promise<any>) {
  error.value = ''
  busy.value = true
  try {
    game.value = await action()
    remember(KEY, game.value?.state === 'finished' ? null : game.value?.id)
    if (game.value?.finished) board.value?.refresh()
  } catch (e: any) {
    error.value = toApiError(e).message
  } finally {
    busy.value = false
  }
}

const start = () => run(() => quiz.newGame(topic.value))
const answer = (choice: number) => run(() => quiz.answer(game.value.id, choice))
const next = () => run(() => quiz.next(game.value.id))

onMounted(async () => {
  const saved = remembered(KEY)
  if (!saved) return
  try {
    game.value = await quiz.load(saved)
  } catch {
    remember(KEY, null)
  }
})
onBeforeUnmount(stopClock)
</script>

<template>
  <section class="stack quiz">
    <NuxtLink to="/" class="back">← Back to games</NuxtLink>
    <h1>Quiz Showdown</h1>
    <Notice :text="error" />

    <form v-if="!game || game.state === 'finished'" class="card row wrap" @submit.prevent="start">
      <label class="grow">Topic <input v-model="topic" maxlength="40" placeholder="space, football, history…" /></label>
      <button class="primary" :disabled="busy">{{ busy ? 'Writing the first question…' : game ? 'Play again' : 'Start' }}</button>
    </form>

    <template v-if="game">
      <div class="row between">
        <span class="pill">Round {{ game.round }} of {{ game.rounds }} · {{ game.topic }}</span>
        <span v-if="asking" class="clock" :class="{ low: seconds <= 5 }">{{ seconds }}s</span>
      </div>

      <div v-if="asking" class="card question">
        <h2>{{ game.question.question }}</h2>
        <div class="options">
          <button v-for="(option, i) in game.question.options" :key="i" class="option" :disabled="busy" @click="answer(i)">
            <span class="letter">{{ 'ABCD'[i] }}</span>{{ option }}
          </button>
        </div>
        <div v-if="seconds === 0" class="row">
          <span class="muted">Time is up.</span>
          <button class="ghost" :disabled="busy" @click="next">Reveal and continue</button>
        </div>
      </div>

      <div v-if="last && !last.skipped" class="card">
        <h3>Round {{ last.round }} result</h3>
        <p v-if="last.host" class="muted">Host: "{{ last.host }}"</p>
        <p>{{ last.question }}</p>
        <p>Right answer: <strong>{{ 'ABCD'[last.correct] }}. {{ last.options[last.correct] }}</strong></p>
        <Notice v-if="last.note" :text="last.note" kind="info" />
        <ul class="picks">
          <li v-for="(choice, who) in last.choices" :key="who" :class="{ right: choice === last.correct }">
            <strong>{{ label(String(who)) }}</strong>:
            {{ choice === null || choice === undefined ? 'no answer' : 'ABCD'[choice] }}
            <span v-if="last.reasons?.[who]" class="muted small"> · {{ last.reasons[who] }}</span>
          </li>
        </ul>
      </div>
      <Notice v-else-if="last?.skipped" :text="last.note" kind="info" />

      <button v-if="game.state === 'between'" class="primary" :disabled="busy" @click="next">
        {{ busy ? 'Writing the next question…' : 'Next round' }}
      </button>

      <div class="card">
        <h3>{{ game.state === 'finished' ? 'Final scores' : 'Scoreboard' }}</h3>
        <ul class="scores">
          <li v-for="(points, who) in game.scores" :key="who" :class="{ me: who === game.you }">
            <span>{{ label(String(who)) }}</span><strong>{{ points }}</strong>
          </li>
        </ul>
      </div>
    </template>

    <Leaderboard ref="board" game="quiz" />
  </section>
</template>
