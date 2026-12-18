<script setup>
import { statusLabel } from '../../utils/format'

defineProps({
  status: { type: String, required: true },
})
</script>

<template>
  <span class="badge" :class="`badge-${status}`">{{ statusLabel(status) }}</span>
</template>
