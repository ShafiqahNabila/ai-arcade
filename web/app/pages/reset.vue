<script setup lang="ts">
const { reset } = useAuth()
const token = ref('')
const password = ref('')
const again = ref('')
const error = ref('')
const done = ref('')
const busy = ref(false)

const checks = computed(() => passwordChecks(password.value, '', '', again.value))

onMounted(() => {
  const found = new URLSearchParams(window.location.hash.slice(1)).get('token')
  if (found) {
    token.value = found
    history.replaceState(null, '', window.location.pathname)
  }
})

async function submit() {
  error.value = ''
  busy.value = true
  try {
    done.value = await reset(token.value, password.value, again.value)
    token.value = ''
  } catch (e: any) {
    error.value = toApiError(e).message
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <section class="auth card">
    <h1>Choose a new password</h1>
    <Notice v-if="!token && !done" text="This page needs the link from your reset email. Ask for a new one." kind="info" />
    <form v-if="token && !done" @submit.prevent="submit">
      <label>New password <input v-model="password" type="password" autocomplete="new-password" required maxlength="256" /></label>
      <label>Type it again <input v-model="again" type="password" autocomplete="new-password" required maxlength="256" /></label>
      <PasswordRules :checks="checks" />
      <Notice :text="error" />
      <button class="primary" type="submit" :disabled="busy || !checks.every((c) => c.ok)">Save new password</button>
    </form>
    <Notice v-if="done" :text="done" kind="good" />
    <p class="small"><NuxtLink to="/login">Go to sign in</NuxtLink> · <NuxtLink to="/forgot">Ask for a new link</NuxtLink></p>
  </section>
</template>
