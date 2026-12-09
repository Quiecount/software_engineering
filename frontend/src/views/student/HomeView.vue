<template>
  <div class="home" v-loading="loading">
    <el-alert v-if="stats.unrated > 0" type="warning" show-icon :closable="false"
              style="margin-bottom: 16px">
      <template #title>
        您有 {{ stats.unrated }} 个已完成的维修超过 3 天未评价，
        <el-link type="primary" :underline="false" style="font-size: 13px"
                 @click="goUnrated">去评价</el-link>
        ，您的反馈能帮助维修服务做得更好
      </template>
    </el-alert>

    <!-- 主视觉区（对标售后宝产品页） -->
    <div class="hero hero-gradient">
      <div class="hero-inner">
        <div class="hero-left">
          <div class="pill-badge hero-badge">🏫 宿舍报修与进度追踪系统</div>
          <h2 class="hero-title">宿舍设施有问题？<br /><span class="hero-highlight">一键报修，进度实时可查</span></h2>
          <p class="hero-sub">在线提交报修 · 管理员智能派单 · 维修全程透明 · 完成即可评价</p>
          <div class="hero-btns">
            <el-button type="primary" size="large" round class="cta-btn"
                       @click="$router.push('/student/submit')">
              <el-icon style="margin-right: 6px"><Promotion /></el-icon>立即报修
            </el-button>
            <el-button size="large" round class="ghost-btn"
                       @click="$router.push('/student/knowledge')">
              <el-icon style="margin-right: 6px"><Reading /></el-icon>先查知识库
            </el-button>
          </div>
        </div>
        <div class="hero-right">
          <div class="glass-card preview-card">
            <div class="preview-head">
              <span>📋 工单追踪</span>
              <el-tag v-if="latestOrder" :type="statusType(latestOrder.status)" size="small"
                      effect="dark" round>{{ statusLabel(latestOrder.status) }}</el-tag>
            </div>
            <template v-if="latestOrder">
              <div class="preview-no">{{ latestOrder.order_no }}</div>
              <div class="preview-desc">{{ latestOrder.building }} {{ latestOrder.room }} ·
                {{ categoryLabel(latestOrder.category) }}</div>
              <div class="mini-steps">
                <template v-for="(s, i) in STATUS_STEPS" :key="s">
                  <div class="step-dot" :class="{ done: i <= activeStep, active: i === activeStep }" />
                  <div v-if="i < STATUS_STEPS.length - 1" class="step-line"
                       :class="{ done: i < activeStep }" />
                </template>
              </div>
              <div class="preview-foot">
                <span v-if="latestOrder.worker_name">维修人员：{{ latestOrder.worker_name }}</span>
                <span v-else>等待派单中…</span>
                <el-link type="primary" :underline="false" style="color: #b9d0ff"
                         @click="goDetail(latestOrder)">查看详情 →</el-link>
              </div>
            </template>
            <template v-else>
              <div class="preview-empty">
                <div class="preview-empty-icon">🧰</div>
                <p>还没有报修记录</p>
                <p class="preview-empty-sub">提交第一张工单，进度随时掌握</p>
              </div>
            </template>
          </div>
        </div>
      </div>
    </div>

    <!-- 数据概览 -->
    <div class="stats-row">
      <div class="stat-card">
        <div class="stat-icon" style="background: linear-gradient(135deg, #2f6bff, #5a85ff)">
          <el-icon><Tickets /></el-icon>
        </div>
        <div>
          <div class="stat-value">{{ stats.total }}</div>
          <div class="stat-label">累计报修</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon" style="background: linear-gradient(135deg, #f59e0b, #fbbf24)">
          <el-icon><Loading /></el-icon>
        </div>
        <div>
          <div class="stat-value">{{ stats.processing }}</div>
          <div class="stat-label">处理中</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon" style="background: linear-gradient(135deg, #10b981, #34d399)">
          <el-icon><CircleCheck /></el-icon>
        </div>
        <div>
          <div class="stat-value">{{ stats.completed }}</div>
          <div class="stat-label">已完成</div>
        </div>
      </div>
    </div>

    <!-- 特性入口（对标售后宝功能区块） -->
    <div class="feature-grid">
      <div class="feature-card" @click="$router.push('/student/submit')">
        <div class="feature-icon" style="background: #eaf1ff; color: #2f6bff"><el-icon><EditPen /></el-icon></div>
        <div class="feature-title">一键报修</div>
        <div class="feature-desc">类型选择 · 拍照上传 · 预约时段，3 分钟完成提交</div>
      </div>
      <div class="feature-card" @click="scrollToOrders">
        <div class="feature-icon" style="background: #fff7e6; color: #f59e0b"><el-icon><DataLine /></el-icon></div>
        <div class="feature-title">进度追踪</div>
        <div class="feature-desc">已提交 → 已派单 → 维修中 → 已完成，全程时间线可见</div>
      </div>
      <div class="feature-card" @click="$router.push('/student/knowledge')">
        <div class="feature-icon" style="background: #e8faf5; color: #10b981"><el-icon><Reading /></el-icon></div>
        <div class="feature-title">报修知识库</div>
        <div class="feature-desc">常见故障自助排查指南，小问题不用等师傅</div>
      </div>
      <div class="feature-card" @click="goUnrated">
        <div class="feature-icon" style="background: #f3edff; color: #8b5cf6"><el-icon><Star /></el-icon></div>
        <div class="feature-title">维修评价</div>
        <div class="feature-desc">速度 + 质量双维度星级评价，反馈助力服务提升</div>
      </div>
    </div>

    <!-- 工单列表 + 公告 -->
    <div class="main-grid">
      <div class="orders-area page-card" ref="ordersRef">
        <div class="section-head">
          <div class="section-title">我的报修</div>
          <el-radio-group v-model="activeTab" size="small">
            <el-radio-button value="all">全部</el-radio-button>
            <el-radio-button value="processing">待处理</el-radio-button>
            <el-radio-button value="done">已完成</el-radio-button>
          </el-radio-group>
        </div>
        <div v-if="filteredOrders.length" class="order-list">
          <OrderCard v-for="o in filteredOrders" :key="o.id" :order="o" @click="goDetail(o)" />
        </div>
        <Empty v-else text="暂无报修记录，点击「立即报修」发起第一次报修吧" />
      </div>
      <div class="notice-area">
        <div class="page-card notice-card">
          <div class="section-head" style="margin-bottom: 10px">
            <div class="section-title">系统公告</div>
            <el-icon color="#f59e0b"><Bell /></el-icon>
          </div>
          <div v-if="announcements.length" class="notice-list">
            <div v-for="a in announcements" :key="a.id" class="notice-item" @click="openNotice(a)">
              <div class="notice-title">{{ a.title }}</div>
              <div class="text-muted">{{ a.created_at }}</div>
            </div>
          </div>
          <Empty v-else text="暂无公告" />
        </div>
      </div>
    </div>

    <el-dialog v-model="noticeVisible" :title="currentNotice.title" width="520px">
      <div class="text-muted" style="margin-bottom: 10px">发布时间：{{ currentNotice.created_at }}</div>
      <div class="notice-content">{{ currentNotice.content }}</div>
    </el-dialog>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'

import { listAnnouncements } from '../../api/announcements'
import { listOrders, studentStats } from '../../api/orders'
import Empty from '../../components/Empty.vue'
import OrderCard from '../../components/OrderCard.vue'
import { STATUS_STEPS, categoryLabel, statusLabel, statusType } from '../../utils/format'

const router = useRouter()
const stats = reactive({ total: 0, processing: 0, completed: 0, unrated: 0 })
const orders = ref([])
const announcements = ref([])
const activeTab = ref('all')
const noticeVisible = ref(false)
const currentNotice = ref({})
const ordersRef = ref(null)
const loading = ref(true)

const latestOrder = computed(() => {
  const processing = orders.value.filter((o) => !['rated'].includes(o.status))
  return (processing.length ? processing : orders.value)[0] || null
})

const activeStep = computed(() => {
  if (!latestOrder.value) return 0
  const idx = STATUS_STEPS.indexOf(latestOrder.value.status)
  return idx < 0 ? 0 : idx
})

const filteredOrders = computed(() => {
  if (activeTab.value === 'processing') {
    return orders.value.filter((o) => ['submitted', 'assigned', 'repairing'].includes(o.status))
  }
  if (activeTab.value === 'done') {
    return orders.value.filter((o) => ['completed', 'rated'].includes(o.status))
  }
  return orders.value
})

function goDetail(order) {
  router.push(`/student/orders/${order.id}`)
}

function goUnrated() {
  activeTab.value = 'done'
  scrollToOrders()
}

function scrollToOrders() {
  if (ordersRef.value) {
    ordersRef.value.scrollIntoView({ behavior: 'smooth', block: 'start' })
  }
}

function openNotice(item) {
  currentNotice.value = item
  noticeVisible.value = true
}

onMounted(async () => {
  try {
    const [statsRes, ordersRes, annoRes] = await Promise.all([
      studentStats(),
      listOrders({ page: 1, page_size: 50 }),
      listAnnouncements({ limit: 5 })
    ])
    Object.assign(stats, statsRes.data)
    orders.value = ordersRes.data.list
    announcements.value = annoRes.data
  } finally {
    loading.value = false
  }
})
</script>

<style scoped>
.hero {
  padding: 40px 44px;
  margin-bottom: 20px;
}

.hero-inner {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 30px;
}

.hero-left {
  flex: 1;
  min-width: 0;
}

.hero-badge {
  background: rgba(255, 255, 255, 0.18);
  color: #eaf1ff;
}

.hero-title {
  font-size: 30px;
  line-height: 1.35;
  margin: 16px 0 12px;
  font-weight: 800;
}

.hero-highlight {
  background: linear-gradient(90deg, #ffe29a, #ffd166);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
}

.hero-sub {
  opacity: 0.88;
  font-size: 14px;
  margin-bottom: 26px;
  letter-spacing: 1px;
}

.hero-btns {
  display: flex;
  gap: 14px;
}

.cta-btn {
  font-weight: 700;
  padding: 0 30px;
  box-shadow: 0 8px 20px rgba(21, 46, 105, 0.35);
}

.ghost-btn {
  background: rgba(255, 255, 255, 0.16);
  border-color: rgba(255, 255, 255, 0.45);
  color: #fff;
}

.ghost-btn:hover {
  background: rgba(255, 255, 255, 0.28);
  border-color: #fff;
  color: #fff;
}

.hero-right {
  width: 320px;
  flex-shrink: 0;
}

.preview-card {
  padding: 20px;
}

.preview-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 14px;
  font-weight: 700;
  margin-bottom: 10px;
}

.preview-no {
  font-size: 15px;
  font-weight: 700;
  letter-spacing: 0.5px;
}

.preview-desc {
  font-size: 13px;
  opacity: 0.85;
  margin: 4px 0 16px;
}

.mini-steps {
  display: flex;
  align-items: center;
  margin-bottom: 16px;
}

.step-dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.3);
  flex-shrink: 0;
}

.step-dot.done {
  background: #fff;
}

.step-dot.active {
  background: #ffd166;
  box-shadow: 0 0 0 4px rgba(255, 209, 102, 0.35);
}

.step-line {
  flex: 1;
  height: 2px;
  background: rgba(255, 255, 255, 0.3);
  margin: 0 4px;
}

.step-line.done {
  background: #fff;
}

.preview-foot {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 13px;
  opacity: 0.9;
}

.preview-empty {
  text-align: center;
  padding: 18px 0 10px;
}

.preview-empty-icon {
  font-size: 44px;
  margin-bottom: 8px;
}

.preview-empty p {
  font-size: 14px;
}

.preview-empty-sub {
  font-size: 12px;
  opacity: 0.75;
  margin-top: 2px;
}

.stats-row {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
  margin-bottom: 20px;
}

.feature-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
  margin-bottom: 20px;
}

.feature-icon {
  width: 44px;
  height: 44px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 22px;
  margin-bottom: 12px;
}

.feature-title {
  font-size: 15px;
  font-weight: 700;
  margin-bottom: 6px;
}

.feature-desc {
  color: #909399;
  font-size: 12.5px;
  line-height: 1.6;
}

.main-grid {
  display: grid;
  grid-template-columns: 1fr 320px;
  gap: 16px;
  align-items: start;
}

.order-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.notice-item {
  padding: 10px 4px;
  border-bottom: 1px solid #f0f2f5;
  cursor: pointer;
}

.notice-item:last-child {
  border-bottom: none;
}

.notice-item:hover .notice-title {
  color: #2f6bff;
}

.notice-title {
  font-size: 14px;
  font-weight: 600;
  margin-bottom: 4px;
}

.notice-content {
  white-space: pre-wrap;
  line-height: 1.8;
  color: #303133;
}

@media (max-width: 1000px) {
  .hero-right {
    display: none;
  }

  .feature-grid {
    grid-template-columns: repeat(2, 1fr);
  }

  .main-grid {
    grid-template-columns: 1fr;
  }

  .stats-row {
    grid-template-columns: 1fr;
  }
}
</style>
