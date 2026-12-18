<script setup>
import BaseButton from './BaseButton.vue'
import Modal from './Modal.vue'

defineProps({
  open: { type: Boolean, default: false },
  title: { type: String, required: true },
  message: { type: String, required: true },
  confirmLabel: { type: String, default: 'Confirm' },
  busy: { type: Boolean, default: false },
  danger: { type: Boolean, default: false },
})

defineEmits(['close', 'confirm'])
</script>

<template>
  <Modal :open="open" :title="title" @close="busy ? null : $emit('close')">
    <p class="lede">{{ message }}</p>
    <div class="form-actions">
      <BaseButton variant="secondary" data-autofocus :disabled="busy" @click="$emit('close')">Cancel</BaseButton>
      <BaseButton :variant="danger ? 'danger' : 'primary'" :loading="busy" @click="$emit('confirm')">
        {{ confirmLabel }}
      </BaseButton>
    </div>
  </Modal>
</template>
