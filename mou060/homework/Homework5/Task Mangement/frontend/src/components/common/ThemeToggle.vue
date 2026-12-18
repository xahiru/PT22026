<script setup>
import { computed } from 'vue'
import { theme, toggleTheme } from '../../composables/useTheme'
import Icon from './Icon.vue'

const label = computed(() => (theme.value === 'dark' ? 'Switch to light mode' : 'Switch to dark mode'))
</script>

<template>
  <button class="btn btn-secondary theme-toggle" type="button" :aria-label="label" @click="toggleTheme">
    <Icon :name="theme === 'dark' ? 'sun' : 'moon'" />
  </button>
</template>
