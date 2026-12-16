<script setup>
import { reactive, watch } from 'vue'
import BaseButton from '../common/BaseButton.vue'
import SelectField from '../common/SelectField.vue'
import TextField from '../common/TextField.vue'
import { PRIORITY_OPTIONS, STATUS_OPTIONS } from '../../utils/format'

const props = defineProps({
  initial: { type: Object, default: null },
  submitting: { type: Boolean, default: false },
  formError: { type: String, default: '' },
  errors: { type: Object, default: () => ({}) },
})

const emit = defineEmits(['submit', 'cancel'])

const form = reactive({
  title: '',
  description: '',
  priority: 'medium',
  status: 'todo',
  due_date: '',
})

watch(
  () => props.initial,
  (task) => {
    form.title = task?.title || ''
    form.description = task?.description || ''
    form.priority = task?.priority || 'medium'
    form.status = task?.status || 'todo'
    form.due_date = task?.due_date || ''
  },
  { immediate: true },
)

function onSubmit() {
  emit('submit', {
    title: form.title,
    description: form.description,
    priority: form.priority,
    status: form.status,
    due_date: form.due_date || null,
  })
}
</script>

<template>
  <form class="form-grid" @submit.prevent="onSubmit">
    <p v-if="formError" class="form-error" role="alert">{{ formError }}</p>
    <TextField id="task-title" v-model="form.title" label="Title" maxlength="180" :error="errors.title" />
    <TextField
      id="task-description"
      v-model="form.description"
      label="Description"
      maxlength="4000"
      multiline
      :error="errors.description"
    />
    <SelectField id="task-priority" v-model="form.priority" label="Priority" :options="PRIORITY_OPTIONS" />
    <SelectField id="task-status" v-model="form.status" label="Status" :options="STATUS_OPTIONS" />
    <div class="field">
      <label class="field-label" for="task-due">Due date</label>
      <input id="task-due" v-model="form.due_date" class="field-control" type="date" />
    </div>
    <div class="form-actions">
      <BaseButton variant="secondary" type="button" :disabled="submitting" @click="emit('cancel')">Cancel</BaseButton>
      <BaseButton type="submit" :loading="submitting">Save task</BaseButton>
    </div>
  </form>
</template>
