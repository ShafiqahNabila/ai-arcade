<script setup lang="ts">
const { signIn, register, health } = useAuth()
const mode = ref<'signin' | 'create'>('signin')
const email = ref('')
const username = ref('')
const password = ref('')
const again = ref('')
const error = ref('')
const busy = ref(false)
const resetOn = ref(true)

const checks = computed(() => passwordChecks(password.value, email.value, username.value, again.value))
const canCreate = computed(
  () => checks.value.every((check) => check.ok) && usernameOk(username.value) && email.value.includes('@'),
)

onMounted(async () => {
  const status = await health()
  resetOn.value = !!status?.password_reset
})

async function submit() {
  error.value = ''
  busy.value = true
  try {
    if (mode.value === 'signin') await signIn(email.value, password.value)
    else await register({ email: email.value, username: username.value, password: password.value, password_again: again.value })
  } catch (e: any) {
    error.value = toApiError(e).message
  } finally {
    busy.value = false
  }
}

function switchTo(next: 'signin' | 'create') {
  mode.value = next
  error.value = ''
  again.value = ''
}
</script>

<template>
  <section class="auth card">
    <div class="tabs">
      <button :class="{ active: mode === 'signin' }" @click="switchTo('signin')">Sign in</button>
      <button :class="{ active: mode === 'create' }" @click="switchTo('create')">Create account</button>
    </div>

    <form @submit.prevent="submit">
      <label>Email <input v-model="email" type="email" autocomplete="email" required maxlength="254" /></label>

      <label v-if="mode === 'create'">
        Username
        <input v-model="username" autocomplete="username" required maxlength="20" />
        <span class="hint" :class="{ ok: usernameOk(username) }">3 to 20 letters, numbers or underscores</span>
      </label>

      <label>
        Password
        <input v-model="password" type="password" :autocomplete="mode === 'signin' ? 'current-password' : 'new-password'"
               required maxlength="256" />
      </label>

      <template v-if="mode === 'create'">
        <label>Type the password again <input v-model="again" type="password" autocomplete="new-password" required maxlength="256" /></label>
        <PasswordRules :checks="checks" />
      </template>

      <Notice :text="error" />
      <button class="primary" type="submit" :disabled="busy || (mode === 'create' && !canCreate)">
        {{ busy ? 'Please wait…' : mode === 'signin' ? 'Sign in' : 'Create account' }}
      </button>
    </form>

    <p v-if="mode === 'signin'" class="small">
      <NuxtLink v-if="resetOn" to="/forgot">Forgot your password?</NuxtLink>
      <span v-else class="muted">Password reset is off.</span>
    </p>
  </section>
</template>
