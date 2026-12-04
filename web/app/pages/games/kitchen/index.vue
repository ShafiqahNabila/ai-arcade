<script setup lang="ts">
const KEY = 'arcade.kitchen'
const kitchen = useKitchen()
const order = ref<any>(null)
const ingredients = ref('rice, egg, carrot, spring onion, soy sauce')
const allergies = ref('')
const servings = ref(2)
const error = ref('')
const busy = ref(false)
const board = ref<any>(null)
let timer: ReturnType<typeof setInterval> | null = null

const cooking = computed(() => ['new', 'cooking'].includes(order.value?.status))

function split(text: string) {
  return text.split(',').map((item) => item.trim()).filter(Boolean)
}

function stop() {
  if (timer) clearInterval(timer)
  timer = null
}

function poll() {
  stop()
  timer = setInterval(async () => {
    try {
      order.value = await kitchen.load(order.value.id)
      if (!cooking.value) {
        stop()
        board.value?.refresh()
      }
    } catch (e: any) {
      error.value = toApiError(e).message
      stop()
    }
  }, 1500)
}

async function cook() {
  error.value = ''
  busy.value = true
  try {
    const created = await kitchen.newOrder()
    remember(KEY, created.id)
    order.value = await kitchen.cook(created.id, split(ingredients.value), split(allergies.value), servings.value)
    poll()
  } catch (e: any) {
    error.value = toApiError(e).message
  } finally {
    busy.value = false
  }
}

function again() {
  stop()
  order.value = null
  remember(KEY, null)
}

onMounted(async () => {
  const saved = remembered(KEY)
  if (!saved) return
  try {
    order.value = await kitchen.load(saved)
    if (cooking.value) poll()
  } catch {
    remember(KEY, null)
  }
})
onBeforeUnmount(stop)
</script>

<template>
  <section class="stack kitchen">
    <NuxtLink to="/" class="back">← Back to games</NuxtLink>
    <h1>Fridge Wars</h1>
    <Notice :text="error" />

    <form v-if="!order" class="card" @submit.prevent="cook">
      <label>
        What is in your fridge? (comma separated, up to 12)
        <textarea v-model="ingredients" rows="3" maxlength="600" />
      </label>
      <label>
        Allergies (comma separated, optional)
        <input v-model="allergies" maxlength="200" placeholder="peanut, dairy" />
      </label>
      <label class="inline">Servings <input v-model.number="servings" type="number" min="1" max="8" /></label>
      <button class="primary" :disabled="busy || !split(ingredients).length">{{ busy ? 'Sending…' : 'Cook!' }}</button>
    </form>

    <div v-if="order" class="columns">
      <div class="card">
        <h3>In the kitchen <span class="pill">{{ order.status }}</span></h3>
        <p class="muted small">Ingredients: {{ (order.ingredients || []).join(', ') }}<span v-if="order.allergies?.length"> · Avoiding: {{ order.allergies.join(', ') }}</span></p>
        <ol class="progress">
          <li v-for="(line, i) in order.progress" :key="i">{{ line }}</li>
          <li v-if="cooking" class="muted">Working…</li>
        </ol>
      </div>

      <div v-if="order.status === 'served' && order.dish" class="card dish">
        <div class="row between">
          <h2>{{ order.dish.recipe.title }}</h2>
          <span class="score">{{ order.dish.score }}/10</span>
        </div>
        <p class="muted">Critic: "{{ order.dish.comment }}"</p>
        <h3>Ingredients</h3>
        <ul><li v-for="(item, i) in order.dish.recipe.ingredients" :key="i">{{ item }}</li></ul>
        <h3>Steps</h3>
        <ol><li v-for="(step, i) in order.dish.recipe.steps" :key="i">{{ step }}</li></ol>
        <p class="small">About {{ order.dish.nutrition.calories_per_serving }} kcal per serving · {{ order.dish.nutrition.tip }}</p>
        <p v-if="order.redos" class="muted small">Sent back {{ order.redos }} time(s) before it passed.</p>
      </div>

      <div v-else-if="order.status === 'refused'" class="card banner lost">
        <h2>Not served</h2>
        <p>{{ order.reason }}</p>
      </div>

      <div v-else-if="order.status === 'failed'" class="card banner lost">
        <h2>Kitchen trouble</h2>
        <p>{{ order.reason }}</p>
      </div>
    </div>

    <button v-if="order && !cooking" class="primary" @click="again">Cook something else</button>

    <Leaderboard ref="board" game="kitchen" />
  </section>
</template>
