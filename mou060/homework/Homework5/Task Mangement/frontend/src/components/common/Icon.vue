<script setup>
defineProps({
  name: { type: String, required: true },
})
</script>

<template>
  <svg class="icon" viewBox="0 0 24 24" aria-hidden="true">
    <template v-if="name === 'sun'">
      <circle cx="12" cy="12" r="4" />
      <path d="M12 2.5v2.5M12 19v2.5M2.5 12H5M19 12h2.5M5 5l1.8 1.8M17.2 17.2 19 19M19 5l-1.8 1.8M6.8 17.2 5 19" />
    </template>
    <template v-else-if="name === 'moon'">
      <path d="M16 3.2A8.2 8.2 0 1 0 20.8 15 6.4 6.4 0 0 1 16 3.2z" />
    </template>
    <template v-else-if="name === 'menu'">
      <path d="M4 7h16M4 12h16M4 17h16" />
    </template>
    <template v-else-if="name === 'close'">
      <path d="M6 6l12 12M18 6 6 18" />
    </template>
    <template v-else-if="name === 'rows'">
      <rect x="4" y="5" width="16" height="14" rx="1.5" />
      <path d="M4 9.5h16M4 14h16M10 5v14" />
    </template>
    <template v-else-if="name === 'grid'">
      <rect x="4" y="4" width="6.5" height="6.5" rx="1.2" />
      <rect x="13.5" y="4" width="6.5" height="6.5" rx="1.2" />
      <rect x="4" y="13.5" width="6.5" height="6.5" rx="1.2" />
      <rect x="13.5" y="13.5" width="6.5" height="6.5" rx="1.2" />
    </template>
    <template v-else-if="name === 'check'">
      <path d="M5 12.5 9.2 17 19 7" />
    </template>
    <template v-else-if="name === 'users'">
      <circle cx="9" cy="8" r="3" />
      <path d="M3.5 19c.6-2.8 2.8-4.2 5.5-4.2s4.9 1.4 5.5 4.2" />
      <circle cx="17" cy="9" r="2.2" />
      <path d="M16 14.8c1.8.3 3.2 1.4 3.8 3.2" />
    </template>
    <template v-else-if="name === 'flag'">
      <path d="M6 20V4M6 5h11l-1.8 3.2L17 11.5H6" />
    </template>
    <template v-else-if="name === 'calendar'">
      <rect x="4" y="5" width="16" height="15" rx="2" />
      <path d="M8 3.5V7M16 3.5V7M4 10h16" />
    </template>
    <template v-else-if="name === 'shield'">
      <path d="M12 3.5 19 6.2v5.2c0 4.2-2.8 7.2-7 8.6-4.2-1.4-7-4.4-7-8.6V6.2z" />
    </template>
    <template v-else-if="name === 'plus'">
      <path d="M12 6v12M6 12h12" />
    </template>
    <template v-else-if="name === 'user'">
      <circle cx="12" cy="8" r="3" />
      <path d="M5.5 19.2c.7-2.8 2.9-4.2 6.5-4.2s5.8 1.4 6.5 4.2" />
    </template>
    <template v-else-if="name === 'chart'">
      <path d="M4 19.5V5M4 19.5h16" />
      <path d="M8 16v-4M12 16V8M16 16v-2" />
    </template>
    <template v-else-if="name === 'logout'">
      <path d="M10 7V5.5A1.5 1.5 0 0 1 11.5 4h6A1.5 1.5 0 0 1 19 5.5v13a1.5 1.5 0 0 1-1.5 1.5h-6A1.5 1.5 0 0 1 10 18.5V17" />
      <path d="M13 12H3m0 0 3-3M3 12l3 3" />
    </template>
    <template v-else-if="name === 'edit'">
      <path d="M4.8 19.2 5.7 15.2 15.2 5.7a1.7 1.7 0 0 1 2.4 0l.7.7a1.7 1.7 0 0 1 0 2.4L8.8 18.3z" />
      <path d="M13.4 7.5 16.5 10.6" />
    </template>
    <template v-else-if="name === 'trash'">
      <path d="M4.5 7h15" />
      <path d="M9.2 7V5.2h5.6V7" />
      <path d="M7.4 7.4 8.2 19h7.6l.8-11.6" />
      <path d="M10.2 11v5M13.8 11v5" />
    </template>
    <template v-else-if="name === 'user-off'">
      <circle cx="9" cy="8" r="3" />
      <path d="M3.6 19c.6-2.6 2.6-4 5.4-4 .9 0 1.7.2 2.4.5" />
      <path d="M15.5 14.5 20.5 19.5M20.5 14.5l-5 5" />
    </template>
    <template v-else-if="name === 'user-check'">
      <circle cx="9" cy="8" r="3" />
      <path d="M3.6 19c.6-2.6 2.6-4 5.4-4 .9 0 1.7.2 2.4.5" />
      <path d="M15 16.2 17.1 18.3 21.2 14" />
    </template>
  </svg>
</template>
