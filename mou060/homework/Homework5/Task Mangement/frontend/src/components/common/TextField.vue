<script setup>
import { ref } from 'vue'

defineProps({
  id: { type: String, required: true },
  label: { type: String, required: true },
  modelValue: { type: String, default: '' },
  type: { type: String, default: 'text' },
  error: { type: String, default: '' },
  hint: { type: String, default: '' },
  autocomplete: { type: String, default: 'off' },
  multiline: { type: Boolean, default: false },
  reveal: { type: Boolean, default: false },
  maxlength: { type: [Number, String], default: undefined },
})

defineEmits(['update:modelValue'])

const visible = ref(false)
</script>

<template>
  <div class="field">
    <label class="field-label" :for="id">{{ label }}</label>
    <div :class="{ 'password-wrap': reveal }">
      <textarea
        v-if="multiline"
        :id="id"
        class="field-control"
        :class="{ 'is-invalid': error }"
        :value="modelValue"
        :maxlength="maxlength"
        :aria-invalid="error ? 'true' : 'false'"
        :aria-describedby="error ? `${id}-error` : hint ? `${id}-hint` : undefined"
        @input="$emit('update:modelValue', $event.target.value)"
      />
      <input
        v-else
        :id="id"
        class="field-control"
        :class="{ 'is-invalid': error }"
        :type="reveal && visible ? 'text' : type"
        :value="modelValue"
        :maxlength="maxlength"
        :autocomplete="autocomplete"
        :aria-invalid="error ? 'true' : 'false'"
        :aria-describedby="error ? `${id}-error` : hint ? `${id}-hint` : undefined"
        @input="$emit('update:modelValue', $event.target.value)"
      />
      <button
        v-if="reveal"
        class="btn btn-ghost btn-small password-toggle"
        type="button"
        :aria-pressed="visible"
        @click="visible = !visible"
      >
        {{ visible ? 'Hide' : 'Show' }}
      </button>
    </div>
    <p v-if="hint && !error" :id="`${id}-hint`" class="field-hint">{{ hint }}</p>
    <p v-if="error" :id="`${id}-error`" class="field-error" role="alert">{{ error }}</p>
  </div>
</template>
