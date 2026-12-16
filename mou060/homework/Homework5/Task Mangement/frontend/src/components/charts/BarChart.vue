<script setup>
import { computed } from 'vue'

const props = defineProps({
  items: { type: Array, required: true },
  label: { type: String, required: true },
  horizontal: { type: Boolean, default: false },
})

const max = computed(() => Math.max(1, ...props.items.map((item) => item.count)))

function widthOf(count) {
  return `${Math.max(count ? 4 : 0, (count / max.value) * 100)}%`
}

function heightOf(count) {
  return `${(count / max.value) * 100}%`
}
</script>

<template>
  <div v-if="horizontal" class="hbars" role="img" :aria-label="label">
    <div v-for="item in items" :key="item.label" class="hbar-row">
      <span>{{ item.label }}</span>
      <div class="hbar-track">
        <div class="hbar-fill" :style="{ width: widthOf(item.count) }"></div>
      </div>
      <span class="legend-count">{{ item.count }}</span>
    </div>
  </div>
  <div v-else class="vbars" role="img" :aria-label="label">
    <div v-for="item in items" :key="item.label" class="vbar">
      <span class="vbar-count">{{ item.count }}</span>
      <div class="vbar-track">
        <div class="vbar-fill" :style="{ height: heightOf(item.count) }"></div>
      </div>
      <span class="vbar-label">{{ item.label }}</span>
    </div>
  </div>
</template>
