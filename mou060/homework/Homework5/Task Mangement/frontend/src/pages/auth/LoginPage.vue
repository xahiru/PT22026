<script setup>
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import BaseButton from '../../components/common/BaseButton.vue'
import TextField from '../../components/common/TextField.vue'
import ThemeToggle from '../../components/common/ThemeToggle.vue'
import { errorMessage } from '../../services/errors'
import { homeFor, login } from '../../stores/auth'

const route = useRoute()
const router = useRouter()
const email = ref('')
const password = ref('')
const errors = ref({})
const formError = ref('')
const submitting = ref(false)

function validate() {
  const next = {}
  if (!email.value.trim()) next.email = 'Email is required.'
  else if (!email.value.includes('@')) next.email = 'Enter a valid email address.'
  if (!password.value) next.password = 'Password is required.'
  errors.value = next
  return Object.keys(next).length === 0
}

async function submit() {
  formError.value = ''
  if (!validate()) return
  submitting.value = true
  try {
    const user = await login(email.value.trim(), password.value)
    const redirect = route.query.redirect
    if (typeof redirect === 'string' && redirect.startsWith('/') && !redirect.startsWith('//')) {
      await router.push(redirect)
    } else {
      await router.push(homeFor(user))
    }
  } catch (error) {
    formError.value = errorMessage(error, 'Sign in failed.')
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
      <section class="auth-card" aria-labelledby="login-title">
        <h1 id="login-title">Sign in</h1>
        <p class="lede">Sign in to view and update your tasks.</p>
        <form class="form-grid" @submit.prevent="submit">
          <p v-if="formError" class="form-error" role="alert">{{ formError }}</p>
          <TextField id="login-email" v-model="email" label="Email" type="email" autocomplete="email" :error="errors.email" />
          <TextField
            id="login-password"
            v-model="password"
            label="Password"
            type="password"
            autocomplete="current-password"
            reveal
            :error="errors.password"
          />
          <BaseButton type="submit" :loading="submitting">Sign in</BaseButton>
        </form>
      </section>
      <p class="auth-switch">
        New to TaskFlow?
        <RouterLink to="/register">Create an account</RouterLink>
      </p>
    </div>
  </main>
</template>
