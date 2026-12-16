<script setup>
import { onMounted, ref } from 'vue'
import api from '../../services/api'
import { errorMessage } from '../../services/errors'
import { formatTimestamp } from '../../utils/format'
import BaseButton from '../../components/common/BaseButton.vue'

const summary = ref(null)
const recent = ref([])
const loading = ref(true)
const loadError = ref('')

async function load() {
  loading.value = true
  loadError.value = ''
  try {
    const [summaryResponse, usersResponse] = await Promise.all([
      api.get('/admin/summary'),
      api.get('/admin/users', { params: { page: 1, page_size: 5 } }),
    ])
    summary.value = summaryResponse.data
    recent.value = usersResponse.data.items
  } catch (error) {
    loadError.value = errorMessage(error, 'The admin overview could not be loaded.')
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
        <h1>Admin overview</h1>
        <p class="lede">Counts from the accounts and tasks stored in TaskFlow.</p>
      </div>
    </div>
    <p v-if="loadError" class="form-error" role="alert">
      {{ loadError }}
      <BaseButton variant="secondary" size="small" @click="load">Retry</BaseButton>
    </p>
    <div v-else-if="loading" class="skeleton-stack" aria-busy="true">
      <span class="visually-hidden">Loading admin overview</span>
      <div class="skeleton"></div>
      <div class="skeleton"></div>
    </div>
    <template v-else>
      <div class="stat-grid">
        <article class="stat-card"><span class="stat-label">Total users</span><p class="stat-value">{{ summary.total_users }}</p></article>
        <article class="stat-card"><span class="stat-label">Active users</span><p class="stat-value">{{ summary.active_users }}</p></article>
        <article class="stat-card"><span class="stat-label">Total tasks</span><p class="stat-value">{{ summary.total_tasks }}</p></article>
        <article class="stat-card"><span class="stat-label">Completed tasks</span><p class="stat-value">{{ summary.completed_tasks }}</p></article>
      </div>
      <div class="section">
        <div class="section-head">
          <h2>Recent users</h2>
          <RouterLink class="text-link" to="/admin/users">Manage users</RouterLink>
        </div>
        <p v-if="!recent.length" class="lede">No accounts have been created yet.</p>
        <ul v-else class="list">
          <li v-for="user in recent" :key="user.id" class="list-row" style="grid-template-columns: minmax(0, 1fr) auto auto">
            <span class="identity">
              <span class="row-title">{{ user.full_name }}</span>
              <span class="row-note">{{ user.email }}</span>
            </span>
            <span class="badge" :class="user.is_active ? 'badge-active' : 'badge-inactive'">
              {{ user.is_active ? 'Active' : 'Inactive' }}
            </span>
            <span class="row-meta">{{ formatTimestamp(user.created_at) }}</span>
          </li>
        </ul>
      </div>
    </template>
  </section>
</template>
