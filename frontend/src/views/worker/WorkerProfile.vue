<template>
  <div class="worker-profile">
    <div class="page-card profile-head worker-hero">
      <div class="profile-user">
        <el-avatar :size="56" style="background: rgba(255,255,255,0.25); font-size: 24px; font-weight: 700">
          {{ user?.name?.charAt(0) }}
        </el-avatar>
        <div class="profile-name">
          {{ user?.name }}
          <span class="role-tag">维修人员</span>
        </div>
      </div>
      <div class="profile-line">
        <div class="line-label">注册时间</div>
        <div class="line-value">{{ user?.created_at || '—' }}</div>
        <div class="line-tip">
          <el-icon><InfoFilled /></el-icon>
          本月已完成 {{ stats.month_completed }} 单，辛苦了！
        </div>
      </div>
      <div class="profile-info-grid">
        <div class="info-item">
          <div class="info-label">工种</div>
          <div class="info-value">{{ user?.specialty || '综合维修' }}</div>
        </div>
        <div class="info-item">
          <div class="info-label">负责区域</div>
          <div class="info-value">{{ user?.area || '未设置' }}</div>
        </div>
        <div class="info-item">
          <div class="info-label">联系电话</div>
          <div class="info-value">{{ user?.phone || '未填写' }}</div>
        </div>
        <div class="info-item">
          <div class="info-label">累计完成</div>
          <div class="info-value">{{ stats.total_completed }} 单</div>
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
          <el-input v-model="form.phone" />
        </el-form-item>
        <el-form-item label="工种">
          <el-input :model-value="form.specialty || '综合维修'" disabled>
            <template #suffix><el-icon><Lock /></el-icon></template>
          </el-input>
          <div class="text-muted lock-tip">由管理员分配，如需调整请联系管理员</div>
        </el-form-item>
        <el-form-item label="负责区域">
          <el-input :model-value="form.area || '未设置'" disabled>
            <template #suffix><el-icon><Lock /></el-icon></template>
          </el-input>
          <div class="text-muted lock-tip">由管理员分配，如需调整请联系管理员</div>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :loading="loading" @click="save">保存修改</el-button>
        </el-form-item>
      </el-form>
    </div>

    <div class="page-card" v-loading="statsLoading">
      <div class="page-title">本月工作量</div>
      <div class="stats-grid">
        <div class="mini-stat">
          <div class="mini-value">{{ stats.month_orders }}</div>
          <div class="mini-label">本月接单</div>
        </div>
        <div class="mini-stat">
          <div class="mini-value">{{ stats.month_completed }}</div>
          <div class="mini-label">本月完成</div>
        </div>
        <div class="mini-stat">
          <div class="mini-value">{{ stats.completion_rate }}%</div>
          <div class="mini-label">完成率</div>
        </div>
        <div class="mini-stat">
          <div class="mini-value">{{ stats.avg_score ?? '—' }}</div>
          <div class="mini-label">平均评分</div>
        </div>
      </div>
      <div class="total-row text-muted">
        累计接单 {{ stats.total_orders }} 单 · 累计完成 {{ stats.total_completed }} 单
      </div>
    </div>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'

import { updateProfile } from '../../api/auth'
import { workerStats } from '../../api/orders'
import { useUserStore } from '../../stores/user'

const userStore = useUserStore()
const user = userStore.user
const loading = ref(false)
const statsLoading = ref(true)

const stats = reactive({
  total_orders: 0,
  total_completed: 0,
  month_orders: 0,
  month_completed: 0,
  completion_rate: 0,
  avg_score: null
})

const form = reactive({
  name: user?.name || '',
  phone: user?.phone || '',
  specialty: user?.specialty || '',
  area: user?.area || ''
})

async function save() {
  if (!form.name.trim()) {
    ElMessage.warning('姓名不能为空')
    return
  }
  loading.value = true
  try {
    const res = await updateProfile({ name: form.name, phone: form.phone })
    userStore.updateUser(res.data)
    ElMessage.success('保存成功')
  } finally {
    loading.value = false
  }
}

onMounted(async () => {
  try {
    const res = await workerStats()
    Object.assign(stats, res.data)
  } finally {
    statsLoading.value = false
  }
})
</script>

<style scoped>
.worker-profile {
  display: flex;
  gap: 16px;
  flex-wrap: wrap;
  align-items: flex-start;
}

.worker-profile > .page-card {
  flex: 1;
  min-width: 340px;
}

.worker-hero {
  flex: 100%;
  background: linear-gradient(120deg, #047857 0%, #10b981 52%, #34d399 100%);
  border-radius: 20px;
  position: relative;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  padding: 24px 28px;
  color: #fff;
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

.stats-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 14px;
}

.mini-stat {
  background: #f0faf6;
  border-radius: 10px;
  padding: 18px;
  text-align: center;
}

.mini-value {
  font-size: 26px;
  font-weight: 700;
  color: #10b981;
}

.mini-label {
  color: #909399;
  font-size: 13px;
  margin-top: 4px;
}

.total-row {
  margin-top: 14px;
  text-align: center;
}

.lock-tip {
  line-height: 1.5;
  margin-top: 2px;
}
</style>
