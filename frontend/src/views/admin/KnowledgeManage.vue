<template>
  <div class="page-card">
    <div class="toolbar">
      <div class="page-title" style="margin-bottom: 0">报修知识库</div>
      <el-button type="primary" @click="openCreate">
        <el-icon style="margin-right: 6px"><Plus /></el-icon>发布知识条目
      </el-button>
    </div>
    <p class="text-muted" style="margin-bottom: 14px">
      学生提交报修前可按类别查看自助排查指南，减少无效工单
    </p>

    <el-table :data="list" v-loading="loading" stripe>
      <el-table-column prop="id" label="ID" width="60" />
      <el-table-column label="适用类型" width="110">
        <template #default="{ row }">
          <el-tag size="small" :type="catTag(row.category)">
            {{ CATEGORY_MAP[row.category]?.icon }} {{ categoryLabel(row.category) }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="title" label="标题" min-width="200" show-overflow-tooltip />
      <el-table-column prop="content" label="内容" min-width="280" show-overflow-tooltip />
      <el-table-column prop="creator_name" label="创建人" width="90" />
      <el-table-column prop="updated_at" label="更新时间" width="140" />
      <el-table-column label="操作" width="140" fixed="right">
        <template #default="{ row }">
          <el-button type="primary" size="small" plain @click="openEdit(row)">编辑</el-button>
          <el-button type="danger" size="small" plain @click="doDelete(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" :title="editingId ? '编辑知识条目' : '发布知识条目'" width="600px">
      <el-form :model="form" label-width="90px">
        <el-form-item label="适用类型" required>
          <el-select v-model="form.category" style="width: 100%">
            <el-option v-for="(c, key) in CATEGORY_MAP" :key="key" :value="key"
                       :label="`${c.icon} ${c.label}`" />
          </el-select>
        </el-form-item>
        <el-form-item label="标题" required>
          <el-input v-model="form.title" maxlength="100" placeholder="如：水龙头关不紧一直滴水？先试试这三步" />
        </el-form-item>
        <el-form-item label="排查内容" required>
          <el-input v-model="form.content" type="textarea" :rows="7" maxlength="1000" show-word-limit
                    placeholder="分步骤写出自助排查方法，无法解决时引导学生提交对应类型的报修" />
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

import { createKnowledge, deleteKnowledge, listKnowledge, updateKnowledge } from '../../api/knowledge'
import { CATEGORY_MAP, categoryLabel } from '../../utils/format'

const list = ref([])
const loading = ref(false)
const dialogVisible = ref(false)
const saving = ref(false)
const editingId = ref(null)

const form = reactive({ category: 'water', title: '', content: '' })

function catTag(category) {
  return { water: 'primary', electric: 'warning', furniture: 'success', door: 'info', network: 'primary', other: 'info' }[category] || 'info'
}

async function load() {
  loading.value = true
  try {
    const res = await listKnowledge()
    list.value = res.data
  } finally {
    loading.value = false
  }
}

function openCreate() {
  editingId.value = null
  Object.assign(form, { category: 'water', title: '', content: '' })
  dialogVisible.value = true
}

function openEdit(row) {
  editingId.value = row.id
  Object.assign(form, { category: row.category, title: row.title, content: row.content })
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
      await updateKnowledge(editingId.value, { ...form })
      ElMessage.success('已更新')
    } else {
      await createKnowledge({ ...form })
      ElMessage.success('已发布')
    }
    dialogVisible.value = false
    await load()
  } finally {
    saving.value = false
  }
}

async function doDelete(row) {
  await ElMessageBox.confirm(`确认删除《${row.title}》吗？`, '删除确认', { type: 'warning' })
  await deleteKnowledge(row.id)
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
  margin-bottom: 8px;
}
</style>
