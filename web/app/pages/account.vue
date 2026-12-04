<script setup lang="ts">
const { player, load, signOutEverywhere } = useAuth()
const current = ref('')
const password = ref('')
const again = ref('')
const newName = ref('')
const nameCurrent = ref('')
const deletePassword = ref('')
const message = ref('')
const error = ref('')
const busy = ref(false)

const checks = computed(() =>
  passwordChecks(password.value, player.value?.email ?? '', player.value?.username ?? '', again.value),
)

async function act(action: () => Promise<any>, success: string) {
  error.value = ''
  message.value = ''
  busy.value = true
  try {
    await action()
    message.value = success
  } catch (e: any) {
    error.value = toApiError(e).message
  } finally {
    busy.value = false
  }
}

function changePassword() {
  return act(async () => {
    await api('/api/me/password', { body: { current_password: current.value, password: password.value, password_again: again.value } })
    current.value = password.value = again.value = ''
  }, 'Password changed. Your other devices are signed out.')
}

function changeName() {
  return act(async () => {
    await api('/api/me/username', { body: { current_password: nameCurrent.value, username: newName.value } })
    nameCurrent.value = newName.value = ''
    await load()
  }, 'Username changed.')
}

async function deleteAccount() {
  if (!confirm('Delete your account and every result on every leaderboard? This cannot be undone.')) return
  await act(async () => {
    await api('/api/me/delete', { body: { password: deletePassword.value } })
    player.value = null
    await navigateTo('/login')
  }, 'Account deleted.')
}
</script>

<template>
  <section class="stack narrow">
    <NuxtLink to="/" class="back">← Back to games</NuxtLink>
    <h1>Your account</h1>
    <p class="muted">{{ player?.username }} · {{ player?.game_id }} · {{ player?.email }}</p>
    <Notice :text="message" kind="good" />
    <Notice :text="error" />

    <form class="card" @submit.prevent="changePassword">
      <h2>Change password</h2>
      <label>Current password <input v-model="current" type="password" autocomplete="current-password" required /></label>
      <label>New password <input v-model="password" type="password" autocomplete="new-password" required maxlength="256" /></label>
      <label>Type it again <input v-model="again" type="password" autocomplete="new-password" required maxlength="256" /></label>
      <PasswordRules :checks="checks" />
      <button class="primary" :disabled="busy || !checks.every((c) => c.ok)">Change password</button>
    </form>

    <form class="card" @submit.prevent="changeName">
      <h2>Change username</h2>
      <label>New username <input v-model="newName" required maxlength="20" /></label>
      <label>Current password <input v-model="nameCurrent" type="password" autocomplete="current-password" required /></label>
      <button class="primary" :disabled="busy || !usernameOk(newName)">Change username</button>
    </form>

    <div class="card">
      <h2>Sign out everywhere</h2>
      <p class="muted small">Ends every session on every device, including this one.</p>
      <button class="ghost" :disabled="busy" @click="signOutEverywhere">Sign out everywhere</button>
    </div>

    <form class="card danger" @submit.prevent="deleteAccount">
      <h2>Delete account</h2>
      <p class="muted small">Removes your account and your place on every leaderboard.</p>
      <label>Password <input v-model="deletePassword" type="password" autocomplete="current-password" required /></label>
      <button class="danger" :disabled="busy">Delete my account</button>
    </form>
  </section>
</template>
