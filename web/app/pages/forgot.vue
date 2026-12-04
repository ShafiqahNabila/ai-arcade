<script setup lang="ts">
const { forgot } = useAuth()
const email = ref('')
const sent = ref('')
const error = ref('')
const busy = ref(false)

async function submit() {
  error.value = ''
  busy.value = true
  try {
    sent.value = await forgot(email.value)
  } catch (e: any) {
    error.value = toApiError(e).message
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <section class="auth card">
    <h1>Forgot password</h1>
    <form v-if="!sent" @submit.prevent="submit">
      <label>Email <input v-model="email" type="email" autocomplete="email" required maxlength="254" /></label>
      <Notice :text="error" />
      <button class="primary" type="submit" :disabled="busy">{{ busy ? 'Sending…' : 'Send reset link' }}</button>
    </form>
    <Notice v-else :text="sent" kind="good" />
    <p class="small"><NuxtLink to="/login">Back to sign in</NuxtLink></p>
  </section>
</template>
