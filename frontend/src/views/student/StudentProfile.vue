<template>
  <div class="profile-page">
    <div class="page-card profile-head hero-gradient">
      <div class="profile-user">
        <el-avatar :size="56" style="background: rgba(255,255,255,0.25); font-size: 24px; font-weight: 700">
          {{ user?.name?.charAt(0) }}
        </el-avatar>
        <div class="profile-name">
          {{ user?.name }}
          <span class="role-tag">学生</span>
        </div>
      </div>
      <div class="profile-line">
        <div class="line-label">注册时间</div>
        <div class="line-value">{{ user?.created_at || '—' }}</div>
        <div class="line-tip">
          <el-icon><InfoFilled /></el-icon>
          完善联系方式，维修人员上门前才能找到你
        </div>
      </div>
      <div class="profile-info-grid">
        <div class="info-item">
          <div class="info-label">学号</div>
          <div class="info-value">{{ user?.username }}</div>
        </div>
        <div class="info-item">
          <div class="info-label">楼栋</div>
          <div class="info-value">{{ user?.building || '—' }}</div>
        </div>
        <div class="info-item">
          <div class="info-label">房间</div>
          <div class="info-value">{{ user?.room || '—' }}</div>
        </div>
        <div class="info-item">
          <div class="info-label">联系电话</div>
          <div class="info-value">{{ user?.phone || '未填写' }}</div>
        </div>
      </div>
    </div>

    <div class="page-card">
      <div class="page-title">个人资料</div>
      <el-form :model="form" label-width="90px" style="max-width: 460px">
        <el-form-item label="用户名">
          <el-input :model-value="user?.username" disabled />
        </el-form-item>
        <el-form-item label="姓名">
          <el-input v-model="form.name" />
        </el-form-item>
        <el-form-item label="联系电话">
          <el-input v-model="form.phone" placeholder="便于维修人员联系" />
        </el-form-item>
        <el-form-item label="楼栋号">
          <el-input v-model="form.building" placeholder="如：3栋" />
        </el-form-item>
        <el-form-item label="房间号">
          <el-input v-model="form.room" placeholder="如：302" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :loading="loading" @click="save">保存修改</el-button>
        </el-form-item>
      </el-form>
    </div>

    <div class="page-card" v-loading="statsLoading">
      <div class="page-title">报修统计</div>
      <div class="stats-row">
        <div class="mini-stat">
          <div class="mini-value">{{ stats.total }}</div>
          <div class="mini-label">累计报修</div>
        </div>
        <div class="mini-stat">
          <div class="mini-value">{{ stats.processing }}</div>
          <div class="mini-label">处理中</div>
        </div>
        <div class="mini-stat">
          <div class="mini-value">{{ stats.completed }}</div>
          <div class="mini-label">已完成</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'

import { updateProfile } from '../../api/auth'
import { studentStats } from '../../api/orders'
import { useUserStore } from '../../stores/user'

const userStore = useUserStore()
const user = userStore.user
const loading = ref(false)
const statsLoading = ref(true)
const stats = reactive({ total: 0, processing: 0, completed: 0 })

const form = reactive({
  name: user?.name || '',
  phone: user?.phone || '',
  building: user?.building || '',
  room: user?.room || ''
})

async function save() {
  if (!form.name.trim()) {
    ElMessage.warning('姓名不能为空')
    return
  }
  loading.value = true
  try {
    const res = await updateProfile({ ...form })
    userStore.updateUser(res.data)
    ElMessage.success('保存成功')
  } finally {
    loading.value = false
  }
}

onMounted(async () => {
  try {
    const res = await studentStats()
    Object.assign(stats, res.data)
  } finally {
    statsLoading.value = false
  }
})
</script>

<style scoped>
.profile-page {
  display: flex;
  gap: 16px;
  align-items: flex-start;
  flex-wrap: wrap;
}

.profile-page > .page-card {
  flex: 1;
  min-width: 340px;
}

.profile-head {
  flex: 100%;
  display: flex;
  flex-direction: column;
  padding: 24px 28px;
}

.profile-user {
  display: flex;
  align-items: center;
  gap: 14px;
}

.profile-name {
  font-size: 20px;
  font-weight: 800;
  display: flex;
  align-items: center;
  gap: 10px;
}

.role-tag {
  font-size: 12px;
  background: rgba(255, 255, 255, 0.2);
  border: 1px solid rgba(255, 255, 255, 0.4);
  border-radius: 999px;
  padding: 2px 12px;
  font-weight: 600;
}

.profile-line {
  margin-top: 16px;
}

.line-label {
  font-size: 12px;
  opacity: 0.7;
}

.line-value {
  font-size: 14px;
  font-weight: 600;
  margin-top: 2px;
}

.line-tip {
  font-size: 13px;
  margin-top: 10px;
  display: flex;
  align-items: center;
  gap: 6px;
  opacity: 0.92;
}

.profile-info-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 12px;
  margin-top: 20px;
  padding-top: 18px;
  border-top: 1px solid rgba(255, 255, 255, 0.25);
}

.info-label {
  font-size: 12px;
  opacity: 0.75;
  margin-bottom: 4px;
}

.info-value {
  font-size: 16px;
  font-weight: 700;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.stats-row {
  display: flex;
  gap: 16px;
}

.mini-stat {
  flex: 1;
  background: #f5f8ff;
  border-radius: 10px;
  padding: 20px;
  text-align: center;
}

.mini-value {
  font-size: 28px;
  font-weight: 700;
  color: #2f6bff;
}

.mini-label {
  color: #909399;
  font-size: 13px;
  margin-top: 4px;
}
</style>
