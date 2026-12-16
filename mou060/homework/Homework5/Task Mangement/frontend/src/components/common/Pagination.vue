<script setup>
import { computed } from 'vue'
import BaseButton from './BaseButton.vue'

const props = defineProps({
  page: { type: Number, required: true },
  pageSize: { type: Number, required: true },
  total: { type: Number, required: true },
})

const emit = defineEmits(['update:page'])
const pages = computed(() => Math.max(1, Math.ceil(props.total / props.pageSize)))
</script>

<template>
  <div v-if="total > pageSize" class="pagination">
    <span>Page {{ page }} of {{ pages }}</span>
    <div class="row-actions">
      <BaseButton variant="secondary" size="small" :disabled="page <= 1" @click="emit('update:page', page - 1)">
        Previous
      </BaseButton>
      <BaseButton variant="secondary" size="small" :disabled="page >= pages" @click="emit('update:page', page + 1)">
        Next
      </BaseButton>
    </div>
  </div>
</template>
