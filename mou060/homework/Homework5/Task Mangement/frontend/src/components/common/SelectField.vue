<script setup>
defineProps({
  id: { type: String, required: true },
  label: { type: String, required: true },
  modelValue: { type: String, default: '' },
  options: { type: Array, required: true },
  allowEmpty: { type: Boolean, default: false },
  emptyLabel: { type: String, default: 'Any' },
})

defineEmits(['update:modelValue'])
</script>

<template>
  <div class="field">
    <label class="field-label" :for="id">{{ label }}</label>
    <select
      :id="id"
      class="select-control"
      :value="modelValue"
      @change="$emit('update:modelValue', $event.target.value)"
    >
      <option v-if="allowEmpty" value="">{{ emptyLabel }}</option>
      <option v-for="option in options" :key="option.value" :value="option.value">
        {{ option.label }}
      </option>
    </select>
  </div>
</template>
