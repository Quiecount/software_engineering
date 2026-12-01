<template>
  <div class="page-card">
    <div class="toolbar">
      <div class="page-title" style="margin-bottom: 0">公告列表</div>
      <el-button type="primary" @click="openCreate">
        <el-icon style="margin-right: 6px"><Plus /></el-icon>发布公告
      </el-button>
    </div>

    <el-table :data="list" v-loading="loading" stripe>
      <el-table-column prop="title" label="标题" min-width="180" />
      <el-table-column prop="content" label="内容" min-width="260" show-overflow-tooltip />
      <el-table-column prop="creator_name" label="发布人" width="100" />
      <el-table-column prop="created_at" label="发布时间" width="140" />
      <el-table-column label="有效期" width="140">
        <template #default="{ row }">
          <span v-if="row.expire_at" :class="{ expired: isExpired(row) }">
            {{ isExpired(row) ? '已过期 ' : '' }}{{ row.expire_at }}
          </span>
          <span v-else>长期有效</span>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="140" fixed="right">
        <template #default="{ row }">
          <el-button type="primary" size="small" plain @click="openEdit(row)">编辑</el-button>
          <el-button type="danger" size="small" plain @click="doDelete(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" :title="editingId ? '编辑公告' : '发布公告'" width="560px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="标题" required>
          <el-input v-model="form.title" maxlength="100" placeholder="公告标题" />
        </el-form-item>
        <el-form-item label="内容" required>
          <el-input v-model="form.content" type="textarea" :rows="5" maxlength="1000" show-word-limit
                    placeholder="公告正文内容" />
        </el-form-item>
        <el-form-item label="有效期">
          <el-date-picker v-model="form.expire_at" type="datetime" placeholder="不填则长期有效"
                          value-format="YYYY-MM-DD HH:mm" style="width: 100%" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="save">{{ editingId ? '保存' : '发布' }}</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'

import { createAnnouncement, deleteAnnouncement, listAnnouncements, updateAnnouncement } from '../../api/announcements'

const list = ref([])
const loading = ref(false)
const dialogVisible = ref(false)
const saving = ref(false)
const editingId = ref(null)

const form = reactive({ title: '', content: '', expire_at: null })

function isExpired(row) {
  return !!row.expire_at && new Date(row.expire_at.replace(' ', 'T')) < new Date()
}

async function load() {
  loading.value = true
  try {
    const res = await listAnnouncements()
    list.value = res.data
  } finally {
    loading.value = false
  }
}

function openCreate() {
  editingId.value = null
  Object.assign(form, { title: '', content: '', expire_at: null })
  dialogVisible.value = true
}

function openEdit(row) {
  editingId.value = row.id
  Object.assign(form, {
    title: row.title,
    content: row.content,
    expire_at: row.expire_at || null
  })
  dialogVisible.value = true
}

async function save() {
  if (!form.title.trim() || !form.content.trim()) {
    ElMessage.warning('标题和内容不能为空')
    return
  }
  saving.value = true
  try {
    if (editingId.value) {
      await updateAnnouncement(editingId.value, { ...form })
      ElMessage.success('公告已更新')
    } else {
      await createAnnouncement({ ...form })
      ElMessage.success('公告已发布')
    }
    dialogVisible.value = false
    await load()
  } finally {
    saving.value = false
  }
}

async function doDelete(row) {
  await ElMessageBox.confirm(`确认删除公告「${row.title}」吗？`, '删除确认', { type: 'warning' })
  await deleteAnnouncement(row.id)
  ElMessage.success('已删除')
  await load()
}

onMounted(load)
</script>

<style scoped>
.toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.expired {
  color: #f56c6c;
}
</style>
