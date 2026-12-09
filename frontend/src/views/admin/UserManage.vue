<template>
  <div class="page-card">
    <div class="toolbar">
      <el-radio-group v-model="role" @change="onFilterChange">
        <el-radio-button value="">全部</el-radio-button>
        <el-radio-button value="student">学生</el-radio-button>
        <el-radio-button value="worker">维修人员</el-radio-button>
        <el-radio-button value="admin">管理员</el-radio-button>
      </el-radio-group>
      <el-input v-model="keyword" placeholder="搜索用户名/姓名/电话" style="width: 240px" clearable
                @keyup.enter="onFilterChange" @clear="onFilterChange">
        <template #append>
          <el-button :icon="Search" @click="onFilterChange" />
        </template>
      </el-input>
    </div>

    <el-table :data="users" v-loading="loading" stripe>
      <el-table-column prop="id" label="ID" width="60" />
      <el-table-column prop="username" label="用户名" width="120" />
      <el-table-column prop="name" label="姓名" width="100" />
      <el-table-column label="角色" width="100">
        <template #default="{ row }">
          <el-tag :type="roleTag(row.role)" size="small">{{ roleLabel(row.role) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="phone" label="联系电话" width="130" />
      <el-table-column label="详细信息" width="150">
        <template #default="{ row }">
          <span v-if="row.role === 'student'">{{ row.building }} {{ row.room }}</span>
          <span v-else-if="row.role === 'worker'">{{ row.specialty || '-' }}</span>
          <span v-else>-</span>
        </template>
      </el-table-column>
      <el-table-column prop="created_at" label="注册时间" width="140" />
      <el-table-column label="状态" width="90">
        <template #default="{ row }">
          <el-switch :model-value="row.status === 1" :disabled="row.id === me?.id"
                     @change="(val) => toggleStatus(row, val)" />
        </template>
      </el-table-column>
    </el-table>

    <el-pagination
      v-model:current-page="page"
      :page-size="pageSize"
      :total="total"
      layout="total, prev, pager, next"
      style="margin-top: 16px; justify-content: flex-end"
      @current-change="load"
    />
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search } from '@element-plus/icons-vue'

import { listUsers, toggleUserStatus } from '../../api/admin'
import { useUserStore } from '../../stores/user'

const userStore = useUserStore()
const me = userStore.user

const role = ref('')
const keyword = ref('')
const users = ref([])
const loading = ref(false)
const page = ref(1)
const pageSize = 10
const total = ref(0)

function roleLabel(r) {
  return { student: '学生', worker: '维修人员', admin: '管理员' }[r] || r
}

function roleTag(r) {
  return { student: 'primary', worker: 'success', admin: 'warning' }[r] || 'info'
}

function onFilterChange() {
  page.value = 1
  load()
}

async function load() {
  loading.value = true
  try {
    const res = await listUsers({
      role: role.value || undefined,
      keyword: keyword.value || undefined,
      page: page.value,
      page_size: pageSize
    })
    users.value = res.data.list
    total.value = res.data.total
  } finally {
    loading.value = false
  }
}

async function toggleStatus(row, val) {
  if (!val) {
    try {
      await ElMessageBox.confirm(
        `确认禁用账号「${row.name}」吗？禁用后该用户将无法登录系统。`,
        '禁用账号',
        { type: 'warning', confirmButtonText: '确认禁用', cancelButtonText: '取消' }
      )
    } catch (e) {
      return
    }
  }
  await toggleUserStatus(row.id, val ? 1 : 0)
  ElMessage.success(val ? '已启用' : '已禁用')
  await load()
}

onMounted(load)
</script>

<style scoped>
.toolbar {
  display: flex;
  justify-content: space-between;
  margin-bottom: 16px;
}
</style>
