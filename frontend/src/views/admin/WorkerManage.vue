<template>
  <div class="page-card">
    <el-table :data="workers" v-loading="loading" stripe>
      <el-table-column prop="id" label="ID" width="60" />
      <el-table-column prop="name" label="姓名" width="100" />
      <el-table-column prop="phone" label="联系电话" width="130" />
      <el-table-column label="工种" width="120">
        <template #default="{ row }">{{ row.specialty || '-' }}</template>
      </el-table-column>
      <el-table-column label="负责区域" width="120">
        <template #default="{ row }">{{ row.area || '-' }}</template>
      </el-table-column>
      <el-table-column label="在手工单" width="90">
        <template #default="{ row }">
          <el-tag :type="row.active_orders > 3 ? 'danger' : 'info'" size="small">{{ row.active_orders }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="本月完成" width="90" prop="month_completed" />
      <el-table-column label="平均评分" width="90">
        <template #default="{ row }">{{ row.avg_score ?? '—' }}</template>
      </el-table-column>
      <el-table-column label="状态" width="80">
        <template #default="{ row }">
          <el-tag :type="row.status === 1 ? 'success' : 'danger'" size="small">
            {{ row.status === 1 ? '启用' : '禁用' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="90" fixed="right">
        <template #default="{ row }">
          <el-button type="primary" size="small" plain @click="openEdit(row)">编辑</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="editVisible" title="编辑维修人员" width="440px">
      <el-form :model="editForm" label-width="90px">
        <el-form-item label="姓名">
          <el-input v-model="editForm.name" />
        </el-form-item>
        <el-form-item label="联系电话">
          <el-input v-model="editForm.phone" />
        </el-form-item>
        <el-form-item label="工种">
          <el-select v-model="editForm.specialty" style="width: 100%">
            <el-option v-for="s in specialties" :key="s" :label="s" :value="s" />
          </el-select>
        </el-form-item>
        <el-form-item label="负责区域">
          <el-input v-model="editForm.area" placeholder="如：1-4栋" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="editVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="save">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'

import { listWorkers, updateUser } from '../../api/admin'

const workers = ref([])
const loading = ref(false)
const editVisible = ref(false)
const saving = ref(false)
const editId = ref(null)
const specialties = ['水电维修', '家具维修', '门窗维修', '网络维护', '综合维修']

const editForm = reactive({ name: '', phone: '', specialty: '', area: '' })

async function load() {
  loading.value = true
  try {
    const res = await listWorkers()
    workers.value = res.data
  } finally {
    loading.value = false
  }
}

function openEdit(row) {
  editId.value = row.id
  Object.assign(editForm, {
    name: row.name,
    phone: row.phone || '',
    specialty: row.specialty || '',
    area: row.area || ''
  })
  editVisible.value = true
}

async function save() {
  saving.value = true
  try {
    await updateUser(editId.value, { ...editForm })
    ElMessage.success('保存成功')
    editVisible.value = false
    await load()
  } finally {
    saving.value = false
  }
}

onMounted(load)
</script>
