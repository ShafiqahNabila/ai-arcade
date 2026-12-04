<script setup lang="ts">
const KEY = 'arcade.mystery'
const MAX_QUESTION = 200
const mystery = useMystery()
const game = ref<any>(null)
const error = ref('')
const busy = ref(false)
const live = ref<{ who: string; text: string } | null>(null)
const suspect = ref('s1')
const question = ref('')
const filesQuestion = ref('')
const accused = ref('')
const weapon = ref('')
const board = ref<any>(null)

const LABELS: Record<string, string> = {
  detective: 'You', narrator: 'Narrator', clue: 'Clue found', files: 'Case files', sources: 'Sources', verdict: 'Verdict',
}
const names = computed<Record<string, string>>(() =>
  Object.fromEntries((game.value?.suspects ?? []).map((s: any) => [s.id, s.name])),
)
const playing = computed(() => game.value?.status === 'playing')
const locked = computed(() => busy.value || !playing.value || !!game.value?.pending)

function speaker(who: string) {
  return names.value[who] ?? LABELS[who] ?? who
}

async function run(action: () => Promise<any>) {
  error.value = ''
  busy.value = true
  try {
    game.value = await action()
    remember(KEY, game.value?.id)
    if (game.value?.finished) board.value?.refresh()
  } catch (e: any) {
    error.value = toApiError(e).message
  } finally {
    busy.value = false
  }
}

function start() {
  return run(() => mystery.newGame())
}

async function ask() {
  if (!game.value || question.value.trim().length < 3) return
  error.value = ''
  busy.value = true
  live.value = { who: suspect.value, text: '' }
  try {
    const view = await mystery.ask(game.value.id, suspect.value, question.value, (word) => {
      if (live.value) live.value.text += word
    })
    if (view) game.value = view
    question.value = ''
  } catch (e: any) {
    error.value = toApiError(e).message
  } finally {
    live.value = null
    busy.value = false
  }
}

function search(room: string) {
  return run(() => mystery.search(game.value.id, room))
}

async function readFiles() {
  if (filesQuestion.value.trim().length < 3) return
  await run(() => mystery.files(game.value.id, filesQuestion.value))
  filesQuestion.value = ''
}

function accuse() {
  if (!accused.value || !weapon.value) return
  return run(() => mystery.accuse(game.value.id, accused.value, weapon.value))
}

function confirmAccusation(yes: boolean) {
  return run(() => mystery.confirm(game.value.id, yes))
}

onMounted(async () => {
  const saved = remembered(KEY)
  if (!saved) return
  try {
    game.value = await mystery.load(saved)
  } catch {
    remember(KEY, null)
  }
})
</script>

<template>
  <section class="stack mystery">
    <NuxtLink to="/" class="back">← Back to games</NuxtLink>
    <div class="row between">
      <h1>Midnight Mansion</h1>
      <button class="ghost" :disabled="busy" @click="start">{{ game ? 'New case' : 'Start a case' }}</button>
    </div>
    <Notice :text="error" />

    <p v-if="!game" class="muted">Press "Start a case" to begin.</p>

    <template v-if="game">
      <div class="card intro">
        <h2>{{ game.title }}</h2>
        <p>{{ game.victim }}</p>
        <p class="muted small">{{ game.intro }}</p>
      </div>

      <div v-if="game.finished" class="card banner" :class="game.status">
        <h2>{{ game.status === 'won' ? 'Case solved!' : 'Case lost' }}</h2>
        <p>{{ game.history.at(-1)?.text }}</p>
        <button class="primary" @click="start">Play a new case</button>
      </div>

      <div class="columns">
        <div class="stack">
          <div class="card">
            <h3>Question a suspect <span class="pill">{{ game.questions_left }} left</span></h3>
            <div class="suspects">
              <label v-for="s in game.suspects" :key="s.id" class="choice" :class="{ active: suspect === s.id }">
                <input v-model="suspect" type="radio" :value="s.id" :disabled="locked" />
                <strong>{{ s.name }}</strong> <span class="muted small">{{ s.role }}</span>
              </label>
            </div>
            <form @submit.prevent="ask">
              <textarea v-model="question" :maxlength="MAX_QUESTION" rows="2" placeholder="Where were you at eleven?"
                        :disabled="locked || game.questions_left === 0" />
              <div class="row between">
                <span class="muted small">{{ question.length }}/{{ MAX_QUESTION }}</span>
                <button class="primary" :disabled="locked || game.questions_left === 0 || question.trim().length < 3">Ask</button>
              </div>
            </form>
          </div>

          <div class="card">
            <h3>Search a room</h3>
            <div class="row wrap">
              <button v-for="r in game.rooms" :key="r.id" class="ghost" :disabled="locked" @click="search(r.id)">
                {{ r.name }}<span v-if="game.searched.includes(r.id)"> ✓</span>
              </button>
            </div>
          </div>

          <div class="card">
            <h3>Read the case files</h3>
            <form class="row" @submit.prevent="readFiles">
              <input v-model="filesQuestion" :maxlength="MAX_QUESTION" placeholder="What did the coroner find?" :disabled="locked" />
              <button class="ghost" :disabled="locked || filesQuestion.trim().length < 3">Search</button>
            </form>
          </div>

          <div class="card">
            <h3>Accuse (one chance)</h3>
            <form class="row wrap" @submit.prevent="accuse">
              <select v-model="accused" :disabled="locked">
                <option value="" disabled>Who?</option>
                <option v-for="s in game.suspects" :key="s.id" :value="s.id">{{ s.name }}</option>
              </select>
              <select v-model="weapon" :disabled="locked">
                <option value="" disabled>With what?</option>
                <option v-for="w in game.weapons" :key="w.id" :value="w.id">{{ w.name }}</option>
              </select>
              <button class="danger" :disabled="locked || !accused || !weapon">Accuse</button>
            </form>
          </div>
        </div>

        <div class="stack">
          <div class="card log">
            <h3>Case log</h3>
            <p v-if="!game.history.length && !live" class="muted">Nothing yet. Ask your first question.</p>
            <div v-for="(line, i) in game.history" :key="i" class="line" :class="line.who">
              <span class="who">{{ speaker(line.who) }}</span>
              <span>{{ line.text }}</span>
            </div>
            <div v-if="live" class="line suspect typing">
              <span class="who">{{ speaker(live.who) }}</span>
              <span>{{ live.text || '…' }}</span>
            </div>
          </div>
          <div class="card">
            <h3>Clues found ({{ game.clues.length }})</h3>
            <p v-if="!game.clues.length" class="muted small">Search the rooms.</p>
            <ul>
              <li v-for="(clue, i) in game.clues" :key="i">{{ clue }}</li>
            </ul>
          </div>
        </div>
      </div>

      <div v-if="game.pending" class="overlay">
        <div class="card dialog">
          <h2>{{ game.pending.question }}</h2>
          <p class="muted">If you are wrong, the case is lost.</p>
          <div class="row">
            <button class="danger" :disabled="busy" @click="confirmAccusation(true)">Yes, I am sure</button>
            <button class="ghost" :disabled="busy" @click="confirmAccusation(false)">No, keep investigating</button>
          </div>
        </div>
      </div>
    </template>

    <Leaderboard ref="board" game="mystery" />
  </section>
</template>
