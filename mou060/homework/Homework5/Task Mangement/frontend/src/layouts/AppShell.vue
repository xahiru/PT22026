<script setup>
import { computed, onBeforeUnmount, ref, watch } from 'vue'
import { RouterLink, useRoute } from 'vue-router'
import { authState, clearSession } from '../stores/auth'
import Icon from '../components/common/Icon.vue'
import ThemeToggle from '../components/common/ThemeToggle.vue'

const route = useRoute()
const open = ref(false)
const notice = ref('')
const desktopQuery = window.matchMedia('(min-width: 961px)')
const desktop = ref(desktopQuery.matches)

function onDesktopChange(event) {
  desktop.value = event.matches
  if (event.matches) open.value = false
}

const shell = computed(() => (route.matched.some((record) => record.meta.shell === 'admin') ? 'admin' : 'user'))
const items = computed(() =>
  shell.value === 'admin'
    ? [
        { to: '/admin', label: 'Overview', icon: 'grid' },
        { to: '/admin/users', label: 'Users', icon: 'users' },
        { to: '/admin/analytics', label: 'Analytics', icon: 'chart' },
        { to: '/admin/profile', label: 'Profile', icon: 'user' },
      ]
    : [
        { to: '/app', label: 'Overview', icon: 'grid' },
        { to: '/app/tasks', label: 'My tasks', icon: 'check' },
        { to: '/app/profile', label: 'Profile', icon: 'user' },
      ],
)
const sectionLabel = computed(() => (shell.value === 'admin' ? 'Administration' : 'Workspace'))
const initials = computed(() => {
  const parts = (authState.user?.full_name || '').trim().split(/\s+/).filter(Boolean)
  if (!parts.length) return '?'
  const first = parts[0][0] || ''
  const last = parts.length > 1 ? parts[parts.length - 1][0] : ''
  return `${first}${last}`.toUpperCase()
})

function isCurrent(path) {
  return route.path === path
}

function close() {
  open.value = false
}

async function onLogout() {
  clearSession()
  const router = (await import('../router')).default
  router.push({ name: 'login' })
}

if (sessionStorage.getItem('taskflow.notice')) {
  notice.value = sessionStorage.getItem('taskflow.notice')
  sessionStorage.removeItem('taskflow.notice')
}

watch(open, (value) => {
  document.body.style.overflow = value ? 'hidden' : ''
})

desktopQuery.addEventListener('change', onDesktopChange)

onBeforeUnmount(() => {
  desktopQuery.removeEventListener('change', onDesktopChange)
  document.body.style.overflow = ''
})
</script>

<template>
  <div class="shell">
    <a class="skip-link" href="#main">Skip to content</a>
    <header class="mobile-bar">
      <button
        class="btn btn-secondary menu-button"
        type="button"
        aria-controls="app-nav"
        :aria-expanded="open ? 'true' : 'false'"
        @click="open = !open"
      >
        <Icon :name="open ? 'close' : 'menu'" />
        <span class="visually-hidden">{{ open ? 'Close menu' : 'Open menu' }}</span>
      </button>
      <RouterLink class="brand" to="/" @click="close">TaskFlow</RouterLink>
      <ThemeToggle />
    </header>
    <button v-if="open" class="backdrop" type="button" aria-label="Close menu" @click="close"></button>
    <aside id="app-nav" class="sidebar" :class="{ 'is-open': open }" :inert="!desktop && !open">
      <RouterLink class="brand" to="/" @click="close">
        <span class="brand-mark" aria-hidden="true">
          <Icon name="check" />
        </span>
        TaskFlow
      </RouterLink>
      <nav class="side-nav" :aria-label="sectionLabel">
        <RouterLink
          v-for="item in items"
          :key="item.to"
          class="side-link"
          :class="{ 'is-active': isCurrent(item.to) }"
          :to="item.to"
          :aria-current="isCurrent(item.to) ? 'page' : undefined"
          @click="close"
        >
          <Icon :name="item.icon" />
          {{ item.label }}
        </RouterLink>
      </nav>
      <div class="sidebar-account">
        <div class="account-row">
          <span class="avatar" aria-hidden="true">{{ initials }}</span>
          <div>
            <p class="account-name">{{ authState.user?.full_name }}</p>
            <p class="account-meta">{{ authState.user?.email }}</p>
          </div>
        </div>
        <button class="btn btn-secondary" type="button" @click="onLogout">
          <Icon name="logout" />
          Log out
        </button>
      </div>
    </aside>
    <div class="shell-main">
      <header class="topbar">
        <p class="topbar-title">{{ sectionLabel }}</p>
        <ThemeToggle />
      </header>
      <main id="main" class="content">
        <p v-if="notice" class="banner" role="status">{{ notice }}</p>
        <slot />
      </main>
    </div>
  </div>
</template>
