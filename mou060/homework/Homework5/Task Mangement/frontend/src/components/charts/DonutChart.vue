<script setup>
import { computed } from 'vue'

const props = defineProps({
  items: { type: Array, required: true },
  center: { type: [String, Number], required: true },
  caption: { type: String, required: true },
})

const total = computed(() => props.items.reduce((sum, item) => sum + item.count, 0))

const gradient = computed(() => {
  if (!total.value) return 'var(--chart-track)'
  let cursor = 0
  const stops = []
  for (const item of props.items) {
    if (!item.count) continue
    const start = cursor
    cursor += (item.count / total.value) * 100
    stops.push(`var(${item.color}) ${start}% ${cursor}%`)
  }
  return stops.length ? `conic-gradient(${stops.join(', ')})` : 'var(--chart-track)'
})

const summary = computed(() =>
  props.items.map((item) => `${item.label} ${item.count}`).join(', '),
)
</script>

<template>
  <div class="donut-wrap">
    <div class="donut" :style="{ background: gradient }" role="img" :aria-label="`${caption}. ${summary}`">
      <div class="donut-hole">
        <strong>{{ center }}</strong>
        <span>{{ caption }}</span>
      </div>
    </div>
    <ul class="legend">
      <li v-for="item in items" :key="item.key">
        <span class="swatch" :style="{ background: `var(${item.color})` }"></span>
        <span>{{ item.label }}</span>
        <span class="legend-count">{{ item.count }}</span>
      </li>
    </ul>
  </div>
</template>
