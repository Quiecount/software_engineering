<template>
  <div v-if="order" class="detail-page">
    <div class="page-card head-card">
      <div class="status-banner" :style="{ '--banner-color': bannerColor }">
        <div class="banner-left">
          <div class="banner-no">
            工单号 {{ order.order_no }}
            <el-tag size="small" effect="dark" class="dispatch-tag">{{ dispatchLabel(order.dispatch_type) }}</el-tag>
          </div>
          <div class="banner-status">
            <span class="status-dot" />
            {{ statusLabel(order.status) }}
          </div>
        </div>
        <div class="banner-actions">
          <el-button v-if="order.status === 'submitted'" type="warning" round size="large"
                     class="action-btn" @click="goDispatch">
            去派单
          </el-button>
          <el-button v-else-if="order.status === 'assigned' || order.status === 'repairing'"
                     type="warning" round size="large" plain class="action-btn"
                     @click="goDispatch">
            去转派
          </el-button>
          <div v-if="order.rating" class="rated-box">
            <el-icon color="#ffd166"><StarFilled /></el-icon>
            学生已评价：速度 {{ order.rating.speed_score }} 星 / 质量 {{ order.rating.quality_score }} 星
          </div>
        </div>
      </div>
      <el-descriptions :column="2" border class="info-desc">
        <el-descriptions-item label="报修类型">{{ categoryLabel(order.category) }}</el-descriptions-item>
        <el-descriptions-item label="楼栋房间">{{ order.building }} {{ order.room }}</el-descriptions-item>
        <el-descriptions-item label="报修人">
          {{ order.student_name }}
          <span class="text-muted" style="margin-left: 8px">联系电话：{{ order.student_phone || '-' }}</span>
        </el-descriptions-item>
        <el-descriptions-item label="提交时间">{{ order.created_at }}</el-descriptions-item>
        <el-descriptions-item label="预约时段">{{ order.appointment || '未指定' }}</el-descriptions-item>
        <el-descriptions-item label="计划上门日期">{{ order.scheduled_date || '未约定' }}</el-descriptions-item>
        <el-descriptions-item label="维修人员" :span="2">
          <template v-if="order.worker_name">
            {{ order.worker_name }}（{{ order.worker_specialty || '综合' }}）
            <span class="text-muted" style="margin-left: 8px">联系电话：{{ order.worker_phone || '-' }}</span>
          </template>
          <span v-else class="text-muted">等待派单</span>
        </el-descriptions-item>
        <el-descriptions-item label="故障描述" :span="2">{{ order.description }}</el-descriptions-item>
        <el-descriptions-item v-if="order.materials || order.cost != null" label="材料与费用" :span="2">
          <div class="cost-box">
            <span v-if="order.materials">使用材料：{{ order.materials }}</span>
            <span v-if="order.cost != null" class="cost-value">材料费用：￥{{ order.cost.toFixed(2) }}</span>
          </div>
        </el-descriptions-item>
      </el-descriptions>
    </div>

    <div class="page-card">
      <div class="page-title">维修进度</div>
      <StatusTimeline :order="order" :progress="order.progress" />
    </div>

    <div v-if="reportImages.length || repairImages.length" class="page-card">
      <div class="page-title">图片记录</div>
      <div v-if="reportImages.length" class="img-group">
        <div class="img-label">报修图片</div>
        <div class="img-row">
          <el-image
            v-for="img in reportImages"
            :key="img.id"
            :src="img.url"
            :preview-src-list="reportImages.map((i) => i.url)"
            fit="cover"
            class="img-item"
          />
        </div>
      </div>
      <div v-if="repairImages.length" class="img-group">
        <div class="img-label">维修后图片</div>
        <div class="img-row">
          <el-image
            v-for="img in repairImages"
            :key="img.id"
            :src="img.url"
            :preview-src-list="repairImages.map((i) => i.url)"
            fit="cover"
            class="img-item"
          />
        </div>
      </div>
    </div>

    <div v-if="order.rating" class="page-card">
      <div class="page-title">学生评价</div>
      <div class="rating-box">
        <div class="rate-show">
          <span>响应速度：</span>
          <el-rate :model-value="order.rating.speed_score" disabled />
        </div>
        <div class="rate-show">
          <span>维修质量：</span>
          <el-rate :model-value="order.rating.quality_score" disabled />
        </div>
        <div v-if="order.rating.comment" class="comment">"{{ order.rating.comment }}"</div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import { getOrder } from '../../api/orders'
import StatusTimeline from '../../components/StatusTimeline.vue'
import { categoryLabel, statusLabel } from '../../utils/format'

const route = useRoute()
const router = useRouter()
const order = ref(null)

const reportImages = computed(() => (order.value?.images || []).filter((i) => i.type === 'report'))
const repairImages = computed(() => (order.value?.images || []).filter((i) => i.type === 'repair'))

const DISPATCH_MAP = { manual: '手动派单', auto: '自动派单', grab: '工单池抢单' }

function dispatchLabel(key) {
  return DISPATCH_MAP[key] || key
}

const bannerColor = computed(() => {
  const map = {
    submitted: 'linear-gradient(120deg, #64748b, #94a3b8)',
    assigned: 'linear-gradient(120deg, #d97706, #f59e0b)',
    repairing: 'linear-gradient(120deg, #1d4ed8, #5a85ff)',
    completed: 'linear-gradient(120deg, #059669, #34d399)',
    rated: 'linear-gradient(120deg, #059669, #34d399)'
  }
  return map[order.value?.status] || map.submitted
})

async function loadOrder() {
  const res = await getOrder(route.params.id)
  order.value = res.data
}

function goDispatch() {
  router.push({ path: '/admin/dispatch', query: { orderId: order.value.id } })
}

onMounted(loadOrder)
</script>

<style scoped>
.detail-page {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.head-card {
  padding: 0;
  overflow: hidden;
}

.status-banner {
  background: var(--banner-color);
  color: #fff;
  padding: 22px 24px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 18px;
}

.banner-no {
  font-size: 13px;
  opacity: 0.9;
  margin-bottom: 6px;
  letter-spacing: 0.5px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.dispatch-tag {
  opacity: 0.95;
}

.banner-status {
  font-size: 20px;
  font-weight: 800;
  display: flex;
  align-items: center;
  gap: 8px;
}

.status-dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: #fff;
  box-shadow: 0 0 0 4px rgba(255, 255, 255, 0.3);
}

.banner-actions {
  display: flex;
  align-items: center;
  gap: 12px;
}

.action-btn {
  font-weight: 700;
  box-shadow: 0 6px 16px rgba(21, 46, 105, 0.3);
}

.rated-box {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 14px;
  font-weight: 600;
  background: rgba(255, 255, 255, 0.18);
  padding: 8px 16px;
  border-radius: 999px;
}

.info-desc {
  padding: 0 20px 20px;
}

.cost-box {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.cost-value {
  color: #f56c6c;
  font-weight: 600;
}

.img-group {
  margin-bottom: 16px;
}

.img-label {
  font-size: 13px;
  color: #909399;
  margin-bottom: 8px;
}

.img-row {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
}

.img-item {
  width: 120px;
  height: 120px;
  border-radius: 8px;
}

.rating-box {
  padding: 4px 0;
}

.rate-show {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
  color: #606266;
  font-size: 14px;
}

.comment {
  background: #f8f9fb;
  border-radius: 8px;
  padding: 12px 16px;
  color: #606266;
  margin-top: 8px;
}
</style>
