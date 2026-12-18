<script setup>
import { onMounted, ref, watch } from 'vue'
import api from '../../services/api'
import { errorMessage } from '../../services/errors'
import { pushToast } from '../../stores/toast'
import { authState } from '../../stores/auth'
import { formatTimestamp, roleLabel } from '../../utils/format'
import BaseButton from '../../components/common/BaseButton.vue'
import Icon from '../../components/common/Icon.vue'
import ConfirmDialog from '../../components/common/ConfirmDialog.vue'
import EmptyState from '../../components/common/EmptyState.vue'
import Pagination from '../../components/common/Pagination.vue'
import TextField from '../../components/common/TextField.vue'

const users = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = 10
const search = ref('')
const loading = ref(true)
const loadError = ref('')
const pending = ref(null)
const saving = ref(false)
let searchTimer = 0

async function load() {
  loading.value = true
  loadError.value = ''
  try {
    const { data } = await api.get('/admin/users', {
      params: { page: page.value, page_size: pageSize, q: search.value.trim() || undefined },
    })
    users.value = data.items
    total.value = data.total
  } catch (error) {
    loadError.value = errorMessage(error, 'Users could not be loaded.')
  } finally {
    loading.value = false
  }
}

async function applyStatus() {
  if (!pending.value) return
  saving.value = true
  try {
    await api.patch(`/admin/users/${pending.value.id}/status`, { is_active: !pending.value.is_active })
    pushToast(pending.value.is_active ? 'Account deactivated.' : 'Account activated.')
    pending.value = null
    await load()
  } catch (error) {
    pushToast(errorMessage(error, 'The account status could not be changed.'), 'error')
  } finally {
    saving.value = false
  }
}

watch(search, () => {
  window.clearTimeout(searchTimer)
  searchTimer = window.setTimeout(() => {
    if (page.value !== 1) page.value = 1
    else load()
  }, 250)
})

watch(page, load)
onMounted(load)
</script>

<template>
  <section>
    <div class="page-heading">
      <div>
        <h1>Users</h1>
        <p class="lede">Search accounts and activate or deactivate them.</p>
      </div>
    </div>
    <div class="toolbar">
      <TextField id="user-search" v-model="search" label="Search name or email" type="search" autocomplete="off" />
    </div>
    <p v-if="loadError" class="form-error" role="alert">
      {{ loadError }}
      <BaseButton variant="secondary" size="small" @click="load">Retry</BaseButton>
    </p>
    <div v-else-if="loading" class="skeleton-stack" aria-busy="true">
      <span class="visually-hidden">Loading users</span>
      <div class="skeleton"></div>
      <div class="skeleton"></div>
    </div>
    <EmptyState v-else-if="!users.length" title="No accounts found" message="Try another name or email." />
    <template v-else>
      <div class="data-table users-table">
        <div class="list-head">
          <span>Name</span><span>Email</span><span>Role</span><span>Status</span><span>Registered</span><span>Actions</span>
        </div>
        <ul class="list">
          <li v-for="user in users" :key="user.id" class="list-row">
          <span class="row-title">{{ user.full_name }}</span>
          <span class="row-meta">{{ user.email }}</span>
          <span class="row-meta">{{ roleLabel(user.role) }}</span>
          <span class="badge" :class="user.is_active ? 'badge-active' : 'badge-inactive'">
            {{ user.is_active ? 'Active' : 'Inactive' }}
          </span>
          <span class="row-meta">{{ formatTimestamp(user.created_at) }}</span>
          <div class="row-actions">
            <BaseButton
              v-if="user.id !== authState.user?.id"
              class="btn-icon"
              size="small"
              :variant="user.is_active ? 'danger' : 'secondary'"
              :aria-label="user.is_active ? 'Deactivate' : 'Activate'"
              :title="user.is_active ? 'Deactivate' : 'Activate'"
              @click="pending = user"
            >
              <Icon :name="user.is_active ? 'user-off' : 'user-check'" />
            </BaseButton>
            <span v-else class="row-meta">Current account</span>
          </div>
        </li>
        </ul>
      </div>
      <Pagination :page="page" :page-size="pageSize" :total="total" @update:page="page = $event" />
    </template>
    <ConfirmDialog
      :open="Boolean(pending)"
      :title="pending?.is_active ? 'Deactivate account' : 'Activate account'"
      :message="pending?.is_active
        ? `${pending.full_name} will no longer be able to sign in.`
        : `${pending?.full_name} will be able to sign in again.`"
      :confirm-label="pending?.is_active ? 'Deactivate' : 'Activate'"
      :danger="Boolean(pending?.is_active)"
      :busy="saving"
      @close="pending = null"
      @confirm="applyStatus"
    />
  </section>
</template>
