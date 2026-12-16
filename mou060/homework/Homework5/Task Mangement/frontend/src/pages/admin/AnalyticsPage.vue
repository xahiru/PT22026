<script setup>
import { computed, onMounted, ref } from 'vue'
import BarChart from '../../components/charts/BarChart.vue'
import DonutChart from '../../components/charts/DonutChart.vue'
import BaseButton from '../../components/common/BaseButton.vue'
import api from '../../services/api'
import { errorMessage } from '../../services/errors'
import { priorityLabel, statusLabel } from '../../utils/format'

const data = ref(null)
const loading = ref(true)
const loadError = ref('')

const STATUS_COLORS = {
  todo: '--chart-todo',
  in_progress: '--chart-progress',
  completed: '--chart-done',
}
const PRIORITY_COLORS = {
  low: '--chart-low',
  medium: '--chart-medium',
  high: '--chart-high',
}

const statusSlices = computed(() =>
  (data.value?.tasks_by_status || []).map((item) => ({
    key: item.key,
    label: statusLabel(item.key),
    count: item.count,
    color: STATUS_COLORS[item.key],
  })),
)
const accountSlices = computed(() => [
  { key: 'active', label: 'Active', count: data.value?.active_users || 0, color: '--chart-active' },
  { key: 'inactive', label: 'Inactive', count: data.value?.inactive_users || 0, color: '--chart-inactive' },
])
const priorityBars = computed(() =>
  (data.value?.tasks_by_priority || []).map((item) => ({
    label: priorityLabel(item.key),
    count: item.count,
    color: PRIORITY_COLORS[item.key],
  })),
)
const taskDays = computed(() => (data.value?.tasks_created || []).map(dayPoint))
const accountDays = computed(() => (data.value?.accounts_created || []).map(dayPoint))

function dayPoint(item) {
  const [, month, day] = String(item.day).split('-')
  return { label: `${Number(month)}/${Number(day)}`, count: item.count }
}

async function load() {
  loading.value = true
  loadError.value = ''
  try {
    const response = await api.get('/admin/analytics')
    data.value = response.data
  } catch (error) {
    loadError.value = errorMessage(error, 'Analytics could not be loaded.')
  } finally {
    loading.value = false
  }
}

onMounted(load)
</script>

<template>
  <section>
    <div class="page-heading">
      <div>
        <h1>Analytics</h1>
        <p class="lede">Counts from the accounts and tasks in TaskFlow. </p>
      </div>
    </div>

    <p v-if="loadError" class="form-error" role="alert">
      {{ loadError }}
      <BaseButton variant="secondary" size="small" @click="load">Retry</BaseButton>
    </p>
    <div v-else-if="loading" class="skeleton-stack" aria-busy="true">
      <span class="visually-hidden">Loading analytics</span>
      <div class="skeleton"></div>
      <div class="skeleton"></div>
    </div>
    <template v-else>
      <div class="stat-grid">
        <article class="stat-card">
          <span class="stat-label">Tasks</span>
          <p class="stat-value">{{ data.total_tasks }}</p>
        </article>
        <article class="stat-card">
          <span class="stat-label">Completed</span>
          <p class="stat-value">{{ data.completion_rate }}%</p>
        </article>
        <article class="stat-card">
          <span class="stat-label">Overdue</span>
          <p class="stat-value">{{ data.overdue_tasks }}</p>
        </article>
        <article class="stat-card">
          <span class="stat-label">No due date</span>
          <p class="stat-value">{{ data.tasks_without_due_date }}</p>
        </article>
      </div>

      <div class="chart-grid">
        <article class="chart-card">
          <h2>Tasks by status</h2>
          <DonutChart :items="statusSlices" :center="data.total_tasks" caption="Tasks" />
        </article>
        <article class="chart-card">
          <h2>Accounts</h2>
          <DonutChart :items="accountSlices" :center="data.total_users" caption="Accounts" />
        </article>
        <article class="chart-card">
          <h2>Tasks by priority</h2>
          <BarChart :items="priorityBars" label="Tasks by priority" horizontal />
        </article>
        <article class="chart-card">
          <h2>Due dates</h2>
          <BarChart
            horizontal
            label="Tasks with and without a due date, and overdue tasks"
            :items="[
              { label: 'Overdue', count: data.overdue_tasks },
              { label: 'No due date', count: data.tasks_without_due_date },
              { label: 'Has due date', count: data.total_tasks - data.tasks_without_due_date },
            ]"
          />
        </article>
        <article class="chart-card span-2">
          <h2>Tasks created, last 14 days</h2>
          <BarChart :items="taskDays" label="Tasks created over the last 14 days" />
        </article>
        <article class="chart-card span-2">
          <h2>Accounts created, last 14 days</h2>
          <BarChart :items="accountDays" label="Accounts created over the last 14 days" />
        </article>
      </div>
    </template>
  </section>
</template>
