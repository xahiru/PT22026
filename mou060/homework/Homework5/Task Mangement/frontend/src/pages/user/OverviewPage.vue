<script setup>
import { onMounted, ref } from 'vue'
import api from '../../services/api'
import { errorMessage } from '../../services/errors'
import { pushToast } from '../../stores/toast'
import { authState } from '../../stores/auth'
import { firstName, formatDate } from '../../utils/format'
import BaseButton from '../../components/common/BaseButton.vue'
import Icon from '../../components/common/Icon.vue'
import EmptyState from '../../components/common/EmptyState.vue'
import Modal from '../../components/common/Modal.vue'
import StatusBadge from '../../components/common/StatusBadge.vue'
import TaskForm from '../../components/tasks/TaskForm.vue'

const summary = ref(null)
const recent = ref([])
const loading = ref(true)
const loadError = ref('')
const creating = ref(false)
const saving = ref(false)
const formError = ref('')
const fieldErrorMap = ref({})

function displayCount(value) {
  return value ?? 0
}

async function load() {
  loading.value = true
  loadError.value = ''
  try {
    const [summaryResponse, listResponse] = await Promise.all([
      api.get('/tasks/summary'),
      api.get('/tasks', { params: { page: 1, page_size: 5 } }),
    ])
    summary.value = summaryResponse.data
    recent.value = listResponse.data.items
  } catch (error) {
    loadError.value = errorMessage(error, 'The overview could not be loaded.')
  } finally {
    loading.value = false
  }
}

async function saveTask(payload) {
  saving.value = true
  formError.value = ''
  fieldErrorMap.value = {}
  try {
    await api.post('/tasks', payload)
    creating.value = false
    pushToast('Task created.')
    await load()
  } catch (error) {
    formError.value = errorMessage(error, 'The task could not be saved.')
    const { fieldErrors } = await import('../../services/errors')
    fieldErrorMap.value = fieldErrors(error)
  } finally {
    saving.value = false
  }
}

onMounted(load)
</script>

<template>
  <section>
    <div class="page-heading">
      <div>
        <h1>Hello, {{ firstName(authState.user?.full_name) }}</h1>
        <p class="lede">A quick look at your tasks.</p>
      </div>
      <BaseButton @click="creating = true"><Icon name="plus" /> Create task</BaseButton>
    </div>

    <p v-if="loadError" class="form-error" role="alert">
      {{ loadError }}
      <button class="btn btn-secondary btn-small" type="button" @click="load">Retry</button>
    </p>

    <div v-else-if="loading" class="skeleton-stack" aria-busy="true">
      <span class="visually-hidden">Loading overview</span>
      <div class="skeleton"></div>
      <div class="skeleton"></div>
    </div>

    <template v-else>
      <div class="stat-grid">
        <article class="stat-card">
          <span class="stat-label">All tasks</span>
          <p class="stat-value">{{ displayCount(summary?.total) }}</p>
        </article>
        <article class="stat-card">
          <span class="stat-label">To do</span>
          <p class="stat-value">{{ displayCount(summary?.todo) }}</p>
        </article>
        <article class="stat-card">
          <span class="stat-label">In progress</span>
          <p class="stat-value">{{ displayCount(summary?.in_progress) }}</p>
        </article>
        <article class="stat-card">
          <span class="stat-label">Completed</span>
          <p class="stat-value">{{ displayCount(summary?.completed) }}</p>
        </article>
      </div>

      <div class="section">
        <div class="section-head">
          <h2>Recent tasks</h2>
          <RouterLink class="text-link" to="/app/tasks">View all</RouterLink>
        </div>
        <EmptyState
          v-if="!recent.length"
          title="No tasks yet"
          message="Create your first task to start tracking what needs to be done."
        >
          <BaseButton @click="creating = true">Create task</BaseButton>
        </EmptyState>
        <ul v-else class="list">
          <li v-for="task in recent" :key="task.id" class="list-row" style="grid-template-columns: minmax(0, 1fr) auto auto">
            <span class="row-title">{{ task.title }}</span>
            <StatusBadge :status="task.status" />
            <span class="row-meta">{{ formatDate(task.due_date) }}</span>
          </li>
        </ul>
      </div>
    </template>

    <Modal :open="creating" title="New task" @close="creating = false">
      <TaskForm
        :submitting="saving"
        :form-error="formError"
        :errors="fieldErrorMap"
        @cancel="creating = false"
        @submit="saveTask"
      />
    </Modal>
  </section>
</template>
