<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import api from '../../services/api'
import { errorMessage, fieldErrors } from '../../services/errors'
import { pushToast } from '../../stores/toast'
import { formatDate, formatTimestamp, PRIORITY_OPTIONS, STATUS_OPTIONS } from '../../utils/format'
import BaseButton from '../../components/common/BaseButton.vue'
import Icon from '../../components/common/Icon.vue'
import ConfirmDialog from '../../components/common/ConfirmDialog.vue'
import EmptyState from '../../components/common/EmptyState.vue'
import Modal from '../../components/common/Modal.vue'
import Pagination from '../../components/common/Pagination.vue'
import PriorityBadge from '../../components/common/PriorityBadge.vue'
import SelectField from '../../components/common/SelectField.vue'
import StatusBadge from '../../components/common/StatusBadge.vue'
import TextField from '../../components/common/TextField.vue'
import TaskForm from '../../components/tasks/TaskForm.vue'

const tasks = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = 10
const search = ref('')
const status = ref('')
const priority = ref('')
const loading = ref(true)
const loadError = ref('')
const editorOpen = ref(false)
const editing = ref(null)
const saving = ref(false)
const formError = ref('')
const formFields = ref({})
const pendingDelete = ref(null)
const deleting = ref(false)

const filtersActive = computed(() => Boolean(search.value.trim() || status.value || priority.value))
const view = ref(window.localStorage.getItem('taskflow.tasks.view') === 'grid' ? 'grid' : 'table')
let searchTimer = 0

watch(view, (value) => window.localStorage.setItem('taskflow.tasks.view', value))

async function load() {
  loading.value = true
  loadError.value = ''
  try {
    const { data } = await api.get('/tasks', {
      params: {
        page: page.value,
        page_size: pageSize,
        q: search.value.trim() || undefined,
        status: status.value || undefined,
        priority: priority.value || undefined,
      },
    })
    tasks.value = data.items
    total.value = data.total
  } catch (error) {
    loadError.value = errorMessage(error, 'Tasks could not be loaded.')
  } finally {
    loading.value = false
  }
}

function openCreate() {
  editing.value = null
  formError.value = ''
  formFields.value = {}
  editorOpen.value = true
}

function openEdit(task) {
  editing.value = task
  formError.value = ''
  formFields.value = {}
  editorOpen.value = true
}

async function saveTask(payload) {
  saving.value = true
  formError.value = ''
  formFields.value = {}
  try {
    if (editing.value) {
      await api.patch(`/tasks/${editing.value.id}`, payload)
      pushToast('Task updated.')
    } else {
      await api.post('/tasks', payload)
      pushToast('Task created.')
    }
    editorOpen.value = false
    await load()
  } catch (error) {
    formError.value = errorMessage(error, 'The task could not be saved.')
    formFields.value = fieldErrors(error)
  } finally {
    saving.value = false
  }
}

async function confirmDelete() {
  if (!pendingDelete.value) return
  deleting.value = true
  try {
    await api.delete(`/tasks/${pendingDelete.value.id}`)
    pushToast('Task deleted.')
    pendingDelete.value = null
    if (tasks.value.length === 1 && page.value > 1) {
      page.value -= 1
    }
    await load()
  } catch (error) {
    pushToast(errorMessage(error, 'The task could not be deleted.'), 'error')
  } finally {
    deleting.value = false
  }
}

watch([status, priority], () => {
  if (page.value !== 1) page.value = 1
  else load()
})

watch(search, () => {
  window.clearTimeout(searchTimer)
  searchTimer = window.setTimeout(() => {
    if (page.value !== 1) page.value = 1
    else load()
  }, 250)
})

watch(page, () => load())

onMounted(load)
</script>

<template>
  <section>
    <div class="page-heading">
      <div>
        <h1>My tasks</h1>
        <p class="lede">Search, filter, and update the tasks that belong to you.</p>
      </div>
      <div class="page-actions">
        <div class="view-switch" role="group" aria-label="Task layout">
          <button type="button" :aria-pressed="view === 'table'" aria-label="Table" title="Table" @click="view = 'table'">
            <Icon name="rows" />
          </button>
          <button type="button" :aria-pressed="view === 'grid'" aria-label="Grid" title="Grid" @click="view = 'grid'">
            <Icon name="grid" />
          </button>
        </div>
        <BaseButton @click="openCreate"><Icon name="plus" /> New task</BaseButton>
      </div>
    </div>

    <div class="toolbar">
      <TextField id="task-search" v-model="search" label="Search" type="search" autocomplete="off" />
      <SelectField id="filter-status" v-model="status" label="Status" :options="STATUS_OPTIONS" allow-empty />
      <SelectField id="filter-priority" v-model="priority" label="Priority" :options="PRIORITY_OPTIONS" allow-empty />
    </div>

    <p v-if="loadError" class="form-error" role="alert">
      {{ loadError }}
      <button class="btn btn-secondary btn-small" type="button" @click="load">Retry</button>
    </p>
    <div v-else-if="loading" class="skeleton-stack" aria-busy="true">
      <span class="visually-hidden">Loading tasks</span>
      <div class="skeleton"></div>
      <div class="skeleton"></div>
      <div class="skeleton"></div>
    </div>
    <EmptyState
      v-else-if="!tasks.length && !filtersActive"
      title="No tasks yet"
      message="When you add a task, it will show up in this list."
    >
      <BaseButton @click="openCreate">New task</BaseButton>
    </EmptyState>
    <EmptyState
      v-else-if="!tasks.length"
      title="No matching tasks"
      message="Try a different title, status, or priority."
    />
    <template v-else-if="view === 'grid'">
      <ul class="task-grid">
        <li v-for="task in tasks" :key="task.id" class="task-card">
          <div class="task-card-main">
            <p class="row-title">{{ task.title }}</p>
            <p v-if="task.description" class="row-note">{{ task.description }}</p>
          </div>
          <div class="task-card-meta">
            <PriorityBadge :priority="task.priority" />
            <StatusBadge :status="task.status" />
          </div>
          <div class="task-card-foot">
            <span class="row-meta">{{ formatDate(task.due_date) }}</span>
            <div class="row-actions">
              <BaseButton class="btn-icon" variant="secondary" size="small" aria-label="Edit" title="Edit" @click="openEdit(task)">
                <Icon name="edit" />
              </BaseButton>
              <BaseButton class="btn-icon" variant="danger" size="small" aria-label="Delete" title="Delete" @click="pendingDelete = task">
                <Icon name="trash" />
              </BaseButton>
            </div>
          </div>
        </li>
      </ul>
      <Pagination :page="page" :page-size="pageSize" :total="total" @update:page="page = $event" />
    </template>
    <template v-else>
      <div class="data-table">
        <div class="list-head">
          <span class="col-title">Title</span>
          <span>Priority</span>
          <span>Status</span>
          <span>Due</span>
          <span>Updated</span>
          <span>Actions</span>
        </div>
        <ul class="list">
          <li v-for="task in tasks" :key="task.id" class="list-row">
            <div class="col-title">
              <p class="row-title">{{ task.title }}</p>
              <p v-if="task.description" class="row-note">{{ task.description }}</p>
            </div>
            <PriorityBadge :priority="task.priority" />
            <StatusBadge :status="task.status" />
            <span class="row-meta">{{ formatDate(task.due_date) }}</span>
            <span class="row-meta">{{ formatTimestamp(task.updated_at) }}</span>
            <div class="row-actions">
              <BaseButton class="btn-icon" variant="secondary" size="small" aria-label="Edit" title="Edit" @click="openEdit(task)">
                <Icon name="edit" />
              </BaseButton>
              <BaseButton class="btn-icon" variant="danger" size="small" aria-label="Delete" title="Delete" @click="pendingDelete = task">
                <Icon name="trash" />
              </BaseButton>
            </div>
          </li>
        </ul>
      </div>
      <Pagination :page="page" :page-size="pageSize" :total="total" @update:page="page = $event" />
    </template>

    <Modal :open="editorOpen" :title="editing ? 'Edit task' : 'New task'" @close="editorOpen = false">
      <TaskForm
        :key="editing?.id || 'new'"
        :initial="editing"
        :submitting="saving"
        :form-error="formError"
        :errors="formFields"
        @cancel="editorOpen = false"
        @submit="saveTask"
      />
    </Modal>
    <ConfirmDialog
      :open="Boolean(pendingDelete)"
      title="Delete task?"
      message="This task will be removed from your list. This cannot be undone."
      confirm-label="Delete"
      danger
      :busy="deleting"
      @close="pendingDelete = null"
      @confirm="confirmDelete"
    />
  </section>
</template>
