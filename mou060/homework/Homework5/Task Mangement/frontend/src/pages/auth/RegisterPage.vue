<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import BaseButton from '../../components/common/BaseButton.vue'
import TextField from '../../components/common/TextField.vue'
import ThemeToggle from '../../components/common/ThemeToggle.vue'
import { errorMessage, fieldErrors } from '../../services/errors'
import { homeFor, login, registerAccount } from '../../stores/auth'
import { passwordIssue } from '../../utils/format'

const router = useRouter()
const fullName = ref('')
const email = ref('')
const password = ref('')
const confirm = ref('')
const errors = ref({})
const formError = ref('')
const success = ref('')
const submitting = ref(false)

function validate() {
  const next = {}
  if (!fullName.value.trim()) next.full_name = 'Full name is required.'
  if (!email.value.trim()) next.email = 'Email is required.'
  else if (!email.value.includes('@')) next.email = 'Enter a valid email address.'
  const issue = passwordIssue(password.value)
  if (issue) next.password = issue
  if (password.value !== confirm.value) next.confirm = 'Passwords do not match.'
  errors.value = next
  return Object.keys(next).length === 0
}

async function submit() {
  formError.value = ''
  success.value = ''
  if (!validate()) return
  submitting.value = true
  try {
    await registerAccount({
      full_name: fullName.value.trim(),
      email: email.value.trim(),
      password: password.value,
    })
    success.value = 'Account created. Signing you in.'
    const user = await login(email.value.trim(), password.value)
    await router.push(homeFor(user))
  } catch (error) {
    success.value = ''
    formError.value = errorMessage(error, 'The account could not be created.')
    errors.value = { ...errors.value, ...fieldErrors(error) }
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <main class="auth-page">
    <div class="auth-wrap">
      <div class="auth-top">
        <RouterLink class="brand" to="/">
          <span class="brand-mark" aria-hidden="true">
            <svg class="icon" viewBox="0 0 24 24"><path d="M5 12.5 9.2 17 19 7" /></svg>
          </span>
          TaskFlow
        </RouterLink>
        <ThemeToggle />
      </div>
      <section class="auth-card" aria-labelledby="register-title">
      <h1 id="register-title">Create an account</h1>
      <p class="lede">Create an account to keep your own task list.</p>
      <form class="form-grid" @submit.prevent="submit">
        <p v-if="formError" class="form-error" role="alert">{{ formError }}</p>
        <p v-if="success" class="success-note" role="status">{{ success }}</p>
        <TextField id="register-name" v-model="fullName" label="Full name" autocomplete="name" maxlength="120" :error="errors.full_name" />
        <TextField id="register-email" v-model="email" label="Email" type="email" autocomplete="email" :error="errors.email" />
        <TextField
          id="register-password"
          v-model="password"
          label="Password"
          type="password"
          autocomplete="new-password"
          reveal
          hint="Use at least 8 characters, including one letter and one number."
          :error="errors.password"
        />
        <TextField
          id="register-confirm"
          v-model="confirm"
          label="Confirm password"
          type="password"
          autocomplete="new-password"
          reveal
          :error="errors.confirm"
        />
        <BaseButton type="submit" :loading="submitting">Create account</BaseButton>
      </form>
      </section>
      <p class="auth-switch">
        Already have an account?
        <RouterLink to="/login">Sign in</RouterLink>
      </p>
    </div>
  </main>
</template>
