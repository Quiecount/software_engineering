<template>
  <div class="dashboard" v-loading="loading">
    <!-- 主视觉区 -->
    <div class="hero hero-gradient worker-hero">
      <div class="hero-inner">
        <div class="hero-left">
          <div class="pill-badge hero-badge">🧰 维修工作台</div>
          <h2 class="hero-title">{{ user?.name }}，您好！</h2>
          <p class="hero-sub">
            待接单 {{ counts.assigned }} 单 · 进行中 {{ counts.repairing }} 单 · 今日已完成 {{ todayDone }} 单
          </p>
          <div class="hero-btns">
            <el-button size="large" round class="ghost-btn" @click="$router.push('/worker/schedule')">
              <el-icon style="margin-right: 6px"><Calendar /></el-icon>查看日程日历
            </el-button>
          </div>
        </div>
        <div class="hero-right">
          <div class="glass-card preview-card">
            <div class="preview-head">📅 下一场上门</div>
            <template v-if="nextVisit">
              <div class="preview-no">{{ nextVisit.scheduled_date }}</div>
              <div class="preview-desc">
                {{ nextVisit.building }} {{ nextVisit.room }} · {{ nextVisit.appointment || '时段未指定' }}
              </div>
              <div class="preview-foot">
                <span>{{ categoryLabel(nextVisit.category) }}</span>
                <el-link type="primary" :underline="false" style="color: #c8f4e4"
                         @click="goOrder(nextVisit)">处理工单 →</el-link>
              </div>
            </template>
            <template v-else>
              <div class="preview-empty">
                <div class="preview-empty-icon">🗓️</div>
                <p>暂无上门安排</p>
                <p class="preview-empty-sub">接单时设定计划上门日期即可排班</p>
              </div>
            </template>
          </div>
        </div>
      </div>
    </div>

    <!-- 工单列表区 -->
    <div class="page-card">
      <el-tabs v-model="activeTab" class="work-tabs">
        <el-tab-pane name="pool">
          <template #label>
            工单池
            <el-badge :value="pool.length" :hidden="!pool.length" type="danger" class="tab-badge" />
          </template>
        </el-tab-pane>
        <el-tab-pane name="assigned">
          <template #label>
            待接单
            <el-badge :value="counts.assigned" :hidden="!counts.assigned" class="tab-badge" />
          </template>
        </el-tab-pane>
        <el-tab-pane name="repairing">
          <template #label>
            进行中
            <el-badge :value="counts.repairing" :hidden="!counts.repairing" type="warning" class="tab-badge" />
          </template>
        </el-tab-pane>
        <el-tab-pane name="done" label="已完成" />
      </el-tabs>

      <div v-if="activeTab === 'pool'" class="pool-area">
        <el-alert type="info" :closable="false" show-icon style="margin-bottom: 14px"
                  title="工单池中的工单尚未派发，您可以主动抢单（抢单即接单，直接进入维修中）" />
        <div v-if="pool.length" class="pool-list">
          <div v-for="o in pool" :key="o.id" class="pool-card" :class="{ timeout: o.is_timeout }">
            <div class="pool-main">
              <div class="pool-head">
                <span class="order-no">{{ o.order_no }}</span>
                <el-tag v-if="o.is_timeout" type="danger" size="small" effect="dark" round>超时未处理</el-tag>
                <span class="cat-badge">{{ CATEGORY_MAP[o.category]?.icon }} {{ categoryLabel(o.category) }}</span>
                <span class="loc">
                  <el-icon><Location /></el-icon>
                  {{ o.building }} {{ o.room }}
                </span>
              </div>
              <div class="desc">{{ o.description }}</div>
              <div class="text-muted">提交于 {{ o.created_at }} · 预约 {{ o.appointment || '未指定' }}</div>
            </div>
            <el-button type="primary" round :loading="grabbingId === o.id" class="grab-btn" @click="openGrab(o)">
              立即抢单
            </el-button>
          </div>
        </div>
        <Empty v-else text="工单池暂无可抢工单" />
      </div>

      <template v-else>
        <div v-if="filtered.length" class="order-list">
          <OrderCard v-for="o in filtered" :key="o.id" :order="o" @click="goOrder(o)" />
        </div>
        <Empty v-else :text="emptyText" />
      </template>

      <el-dialog v-model="grabVisible" title="确认抢单" width="440px">
        <el-alert type="info" :closable="false" show-icon style="margin-bottom: 14px"
                  :title="`工单 ${grabTarget?.order_no}（${grabTarget?.building} ${grabTarget?.room}）`"
                  description="抢单即接单，工单将直接进入「维修中」，请尽快安排上门" />
        <el-form label-width="100px">
          <el-form-item label="计划上门日期">
            <el-date-picker v-model="grabForm.scheduled_date" type="date" value-format="YYYY-MM-DD"
                            placeholder="选择计划上门日期（将同步日程日历）" style="width: 100%" />
          </el-form-item>
        </el-form>
        <template #footer>
          <el-button @click="grabVisible = false">取消</el-button>
          <el-button type="primary" :loading="grabbingId === grabTarget?.id" @click="doGrab">确认抢单</el-button>
        </template>
      </el-dialog>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'

import { getSchedule, grabOrder, listOrders } from '../../api/orders'
import Empty from '../../components/Empty.vue'
import OrderCard from '../../components/OrderCard.vue'
import { CATEGORY_MAP, categoryLabel, formatDateLocal } from '../../utils/format'
import { useUserStore } from '../../stores/user'

const router = useRouter()
const userStore = useUserStore()
const user = userStore.user

const activeTab = ref('assigned')
const orders = ref([])
const pool = ref([])
const schedule = ref([])
const grabbingId = ref(null)
const grabVisible = ref(false)
const grabTarget = ref(null)
const loading = ref(true)

function tomorrowStr() {
  const d = new Date()
  d.setDate(d.getDate() + 1)
  const yy = d.getFullYear()
  const mm = String(d.getMonth() + 1).padStart(2, '0')
  const dd = String(d.getDate()).padStart(2, '0')
  return `${yy}-${mm}-${dd}`
}
const grabForm = reactive({ scheduled_date: tomorrowStr() })

const todayStr = formatDateLocal()

const counts = computed(() => ({
  assigned: orders.value.filter((o) => o.status === 'assigned').length,
  repairing: orders.value.filter((o) => o.status === 'repairing').length
}))

const todayDone = computed(() =>
  orders.value.filter((o) => (o.completed_at || '').startsWith(todayStr)).length
)

const nextVisit = computed(() => {
  const upcoming = schedule.value
    .filter((o) => o.scheduled_date >= todayStr)
    .sort((a, b) => a.scheduled_date.localeCompare(b.scheduled_date))
  return upcoming[0] || null
})

const filtered = computed(() => {
  if (activeTab.value === 'done') {
    return orders.value.filter((o) => ['completed', 'rated'].includes(o.status))
  }
  return orders.value.filter((o) => o.status === activeTab.value)
})

const emptyText = computed(() => {
  if (activeTab.value === 'assigned') return '暂无待接单工单，可以去「工单池」主动抢单'
  if (activeTab.value === 'repairing') return '暂无进行中的工单'
  return '暂无已完成工单'
})

function goOrder(order) {
  router.push(`/worker/orders/${order.id}`)
}

function openGrab(order) {
  grabTarget.value = order
  grabForm.scheduled_date = tomorrowStr()
  grabVisible.value = true
}

async function doGrab() {
  const target = grabTarget.value
  if (!target) return
  grabbingId.value = target.id
  try {
    const res = await grabOrder(target.id, { ...grabForm })
    ElMessage.success(res.message)
    grabVisible.value = false
    await Promise.all([loadPool(), loadOrders(), loadSchedule()])
  } catch (e) {
    await Promise.all([loadPool(), loadOrders()])
  } finally {
    grabbingId.value = null
  }
}

async function loadOrders() {
  const res = await listOrders({ page: 1, page_size: 50 })
  orders.value = res.data.list
}

async function loadPool() {
  const res = await listOrders({ scope: 'pool', page: 1, page_size: 50 })
  pool.value = res.data.list
}

async function loadSchedule() {
  const res = await getSchedule()
  schedule.value = res.data
}

onMounted(async () => {
  try {
    await Promise.all([loadOrders(), loadPool(), loadSchedule()])
  } finally {
    loading.value = false
  }
})
</script>

<style scoped>
.worker-hero {
  background: linear-gradient(120deg, #047857 0%, #10b981 52%, #34d399 100%);
  border-radius: 20px;
  padding: 36px 40px;
  margin-bottom: 16px;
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
  color: #d8f7ea;
}

.hero-title {
  font-size: 28px;
  font-weight: 800;
  margin: 14px 0 10px;
}

.hero-sub {
  opacity: 0.9;
  font-size: 14px;
  margin-bottom: 24px;
  letter-spacing: 0.5px;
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
  width: 300px;
  flex-shrink: 0;
}

.preview-card {
  padding: 20px;
}

.preview-head {
  font-size: 14px;
  font-weight: 700;
  margin-bottom: 10px;
}

.preview-no {
  font-size: 20px;
  font-weight: 800;
}

.preview-desc {
  font-size: 13px;
  opacity: 0.85;
  margin: 4px 0 14px;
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
  padding: 14px 0 8px;
}

.preview-empty-icon {
  font-size: 40px;
  margin-bottom: 6px;
}

.preview-empty p {
  font-size: 14px;
}

.preview-empty-sub {
  font-size: 12px;
  opacity: 0.75;
  margin-top: 2px;
}

.work-tabs :deep(.el-tabs__item) {
  font-size: 15px;
}

.work-tabs :deep(.el-tabs__item.is-active) {
  color: #10b981;
}

.work-tabs :deep(.el-tabs__active-bar) {
  background-color: #10b981;
}

.tab-badge {
  margin-left: 6px;
}

.pool-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.pool-card {
  background: #fff;
  border-radius: 12px;
  padding: 14px 16px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.06);
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
  border: 1px solid transparent;
  border-left: 4px solid #10b981;
  transition: box-shadow 0.2s, transform 0.2s;
}

.pool-card:hover {
  box-shadow: 0 6px 16px rgba(16, 185, 129, 0.15);
  transform: translateY(-2px);
}

.pool-card.timeout {
  border-left-color: #f56c6c;
  border-color: #fde2e2;
  background: #fef4f4;
}

.pool-head {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 6px;
  flex-wrap: wrap;
}

.order-no {
  font-weight: 600;
  color: #10b981;
  font-size: 14px;
}

.cat-badge {
  background: #e8faf5;
  color: #059669;
  border-radius: 6px;
  padding: 2px 8px;
  font-size: 12px;
}

.loc {
  color: #606266;
  font-size: 13px;
  display: inline-flex;
  align-items: center;
  gap: 3px;
}

.desc {
  color: #606266;
  font-size: 13px;
  margin-bottom: 6px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  max-width: 640px;
}

.pool-main {
  flex: 1;
  min-width: 0;
}

.grab-btn {
  font-weight: 700;
}

.order-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
  margin-top: 8px;
}

@media (max-width: 900px) {
  .hero-right {
    display: none;
  }
}
</style>
