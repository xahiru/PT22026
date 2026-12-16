<script setup>
import { computed, onMounted, ref } from 'vue'
import BaseButton from '../components/common/BaseButton.vue'
import TextField from '../components/common/TextField.vue'
import api from '../services/api'
import { errorMessage, fieldErrors } from '../services/errors'
import { applyUser, authState, restoreSession } from '../stores/auth'
import { pushToast } from '../stores/toast'

const savedName = ref('')
const fullName = ref('')
const nameErrors = ref({})
const nameError = ref('')
const savingName = ref(false)
const loadingProfile = ref(true)

const nameChanged = computed(() => fullName.value.trim() !== savedName.value)
const canSaveName = computed(() => Boolean(fullName.value.trim()) && nameChanged.value && !savingName.value)

const currentPassword = ref('')
const newPassword = ref('')
const confirmPassword = ref('')
const passwordErrors = ref({})
const passwordError = ref('')
const savingPassword = ref(false)

const passwordChanged = computed(
  () => Boolean(currentPassword.value || newPassword.value || confirmPassword.value),
)
const canUpdatePassword = computed(
  () => Boolean(newPassword.value) && passwordChanged.value && !savingPassword.value,
)

function showAccount(user) {
  const name = String(user?.full_name || '').trim()
  savedName.value = name
  fullName.value = name
}

onMounted(async () => {
  if (!authState.user) await restoreSession()
  if (!authState.user) {
    try {
      const { data } = await api.get('/auth/me')
      applyUser(data)
    } catch {
      loadingProfile.value = false
      return
    }
  }
  showAccount(authState.user)
  loadingProfile.value = false
})

async function saveName() {
  if (!canSaveName.value) return
  nameError.value = ''
  const next = {}
  if (!fullName.value.trim()) next.full_name = 'Full name is required.'
  nameErrors.value = next
  if (Object.keys(next).length) return
  savingName.value = true
  try {
    const { data } = await api.patch('/auth/profile', {
      full_name: fullName.value.trim(),
    })
    applyUser(data)
    showAccount(data)
    pushToast('Name updated.')
  } catch (error) {
    nameError.value = errorMessage(error, 'The name could not be updated.')
    nameErrors.value = fieldErrors(error)
  } finally {
    savingName.value = false
  }
}

async function savePassword() {
  if (!canUpdatePassword.value) return
  passwordError.value = ''
  const next = {}
  if (!currentPassword.value) next.current_password = 'Current password is required.'
  if (!newPassword.value) next.new_password = 'New password is required.'
  else if (newPassword.value.length < 8) next.new_password = 'Password must be at least 8 characters.'
  if (confirmPassword.value !== newPassword.value) next.confirm = 'Passwords do not match.'
  passwordErrors.value = next
  if (Object.keys(next).length) return
  savingPassword.value = true
  try {
    await api.post('/auth/password', {
      current_password: currentPassword.value,
      new_password: newPassword.value,
    })
    currentPassword.value = ''
    newPassword.value = ''
    confirmPassword.value = ''
    pushToast('Password updated.')
  } catch (error) {
    passwordError.value = errorMessage(error, 'The password could not be updated.')
    passwordErrors.value = fieldErrors(error)
  } finally {
    savingPassword.value = false
  }
}
</script>

<template>
  <section>
    <div class="page-heading">
      <div>
        <h1>Profile</h1>
        <p class="lede">Update your name or password. Email stays {{ authState.user?.email || 'the address on this account' }}.</p>
      </div>
    </div>

    <div class="profile-grid">
      <form class="card profile-card" @submit.prevent="saveName">
        <h2>Name</h2>
        <p v-if="nameError" class="form-error" role="alert">{{ nameError }}</p>
        <div v-if="loadingProfile" class="skeleton-stack" aria-busy="true">
          <span class="visually-hidden">Loading profile</span>
          <div class="skeleton"></div>
        </div>
        <div v-else class="form-grid">
          <TextField id="profile-name" v-model="fullName" label="Full name" autocomplete="name" maxlength="120" :error="nameErrors.full_name" />
          <BaseButton type="submit" :disabled="!canSaveName" :loading="savingName">Save name</BaseButton>
        </div>
      </form>

      <form class="card profile-card" @submit.prevent="savePassword">
        <h2>Password</h2>
        <p v-if="passwordError" class="form-error" role="alert">{{ passwordError }}</p>
        <div class="form-grid">
          <TextField
            id="profile-current"
            v-model="currentPassword"
            label="Current password"
            type="password"
            autocomplete="current-password"
            reveal
            :error="passwordErrors.current_password"
          />
          <TextField
            id="profile-new"
            v-model="newPassword"
            label="New password"
            type="password"
            autocomplete="new-password"
            reveal
            hint="Use at least 8 characters, including one letter and one number."
            :error="passwordErrors.new_password"
          />
          <TextField
            id="profile-confirm"
            v-model="confirmPassword"
            label="Confirm new password"
            type="password"
            autocomplete="new-password"
            reveal
            :error="passwordErrors.confirm"
          />
          <BaseButton type="submit" :disabled="!canUpdatePassword" :loading="savingPassword">Update password</BaseButton>
        </div>
      </form>
    </div>
  </section>
</template>
