<script setup>
import { TransitionGroup } from 'vue'
import { dismissToast, toasts } from '../../stores/toast'
</script>

<template>
  <div class="toast-host" aria-live="polite">
    <TransitionGroup name="toast">
      <button
        v-for="toast in toasts"
        :key="toast.id"
        class="toast"
        :class="{ 'toast-error': toast.tone === 'error' }"
        type="button"
        @click="dismissToast(toast.id)"
      >
        {{ toast.message }}
      </button>
    </TransitionGroup>
  </div>
</template>
