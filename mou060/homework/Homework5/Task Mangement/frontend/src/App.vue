<script setup>
import { RouterView, useRoute } from 'vue-router'
import ToastHost from './components/common/ToastHost.vue'

const route = useRoute()
</script>

<template>
  <RouterView v-slot="{ Component }">
    <Transition name="page" mode="out-in">
      <component :is="Component" :key="route.matched[0]?.path || route.path" />
    </Transition>
  </RouterView>
  <ToastHost />
</template>
