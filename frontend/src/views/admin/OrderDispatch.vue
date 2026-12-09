<template>
  <div class="dispatch-page">
    <div class="page-card">
      <div class="toolbar">
        <div class="page-title" style="margin-bottom: 0">
          工单池
          <el-tag type="danger" size="small" style="margin-left: 8px">{{ total }} 单待派</el-tag>
          <el-tag v-if="timeoutCount > 0" type="danger" size="small" effect="dark" style="margin-left: 4px">
            {{ timeoutCount }} 单超时
          </el-tag>
        </div>
        <div class="toolbar-right">
          <span class="text-muted">自动派单</span>
          <el-switch v-model="autoEnabled" @change="toggleAuto" style="margin: 0 10px" />
          <el-button type="primary" plain :loading="batchLoading" @click="doBatchAuto">
            <el-icon style="margin-right: 4px"><MagicStick /></el-icon>一键自动派单
          </el-button>
          <el-input v-model="keyword" placeholder="搜索工单号/位置/描述" style="width: 220px" clearable
                    @keyup.enter="onSearch" @clear="onSearch">
            <template #append>
              <el-button :icon="Search" @click="onSearch" />
            </template>
          </el-input>
        </div>
      </div>

      <el-table :data="orders" v-loading="loading" stripe :row-class-name="rowClass">
        <el-table-column prop="order_no" label="工单号" width="150">
          <template #default="{ row }">
            <span :class="{ 'timeout-text': row.is_timeout }">{{ row.order_no }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="student_name" label="报修人" width="90" />
        <el-table-column label="类型" width="100">
          <template #default="{ row }">{{ categoryLabel(row.category) }}</template>
        </el-table-column>
        <el-table-column label="位置" width="110">
          <template #default="{ row }">{{ row.building }} {{ row.room }}</template>
        </el-table-column>
        <el-table-column prop="description" label="故障描述" show-overflow-tooltip />
        <el-table-column prop="appointment" label="预约时段" width="150" />
        <el-table-column label="提交时间" width="150">
          <template #default="{ row }">
            <div>{{ row.created_at }}</div>
            <el-tag v-if="row.is_timeout" type="danger" size="small" effect="dark">超时未派单</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="100" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" size="small" @click="openAssign(row)">派单</el-button>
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

    <div class="page-card">
      <div class="page-title">全部工单（转派）</div>
      <el-radio-group v-model="statusFilter" style="margin-bottom: 12px" @change="loadAll">
        <el-radio-button value="assigned">待接单</el-radio-button>
        <el-radio-button value="repairing">维修中</el-radio-button>
      </el-radio-group>
      <el-table :data="allOrders" v-loading="allLoading" stripe max-height="420">
        <el-table-column prop="order_no" label="工单号" width="150" />
        <el-table-column prop="worker_name" label="当前维修人员" width="120" />
        <el-table-column label="类型" width="100">
          <template #default="{ row }">{{ categoryLabel(row.category) }}</template>
        </el-table-column>
        <el-table-column label="位置" width="110">
          <template #default="{ row }">{{ row.building }} {{ row.room }}</template>
        </el-table-column>
        <el-table-column prop="description" label="故障描述" show-overflow-tooltip />
        <el-table-column label="状态" width="90">
          <template #default="{ row }">
            <el-tag :type="statusType(row.status)" size="small">{{ statusLabel(row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="100" fixed="right">
          <template #default="{ row }">
            <el-button type="warning" size="small" plain @click="openReassign(row)">转派</el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <el-dialog v-model="assignVisible" :title="isReassign ? '工单转派' : '工单派单'" width="460px">
      <div class="assign-info text-muted">
        工单：{{ currentOrder?.order_no }} · {{ currentOrder?.building }} {{ currentOrder?.room }}
      </div>
      <el-alert v-if="currentOrder?.rejected_by?.length" type="warning" show-icon :closable="false"
                class="reject-alert">
        <template #title>该工单曾被以下人员拒单，请避免重复派单：</template>
        <div v-for="r in currentOrder.rejected_by" :key="r.worker_id" class="reject-line">
          {{ r.worker_name }}：{{ r.reason || '未填写原因' }}
        </div>
      </el-alert>
      <el-select v-model="selectedWorker" placeholder="选择维修人员" style="width: 100%" size="large">
        <el-option v-for="w in sortedWorkers" :key="w.id" :value="w.id" :disabled="w.disabled"
                    :label="`${w.name}（${w.specialty || '综合'} · 在手 ${w.active_orders} 单）`">
          <div class="worker-option">
            <span>
              {{ w.name }}（{{ w.specialty || '综合' }}）
              <el-tag v-if="isAreaMatch(w)" type="success" size="small" style="margin-left: 4px">
                负责该区域
              </el-tag>
              <el-tag v-if="isRejected(w)" type="danger" size="small" style="margin-left: 4px" effect="dark">
                曾拒单
              </el-tag>
              <el-tag v-if="w.disabled" type="danger" size="small" style="margin-left: 4px" effect="plain">
                工种不符
              </el-tag>
            </span>
            <span class="text-muted">在手 {{ w.active_orders }} 单 · 评分 {{ w.avg_score ?? '—' }}</span>
          </div>
        </el-option>
      </el-select>
      <p class="text-muted" style="margin-top: 10px">
        已按「工种匹配 + 区域就近」优先排序，并默认选中推荐人员；工种不符的人员不可选（仅当无匹配工种时可跨工种指派）
      </p>
      <template #footer>
        <el-button @click="assignVisible = false">取消</el-button>
        <el-button type="primary" :loading="assignLoading" @click="doAssign">
          {{ isReassign ? '确认转派' : '确认派单' }}
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search } from '@element-plus/icons-vue'
import { useRoute, useRouter } from 'vue-router'

import { batchAutoDispatch, getConfig, listWorkers, updateConfig } from '../../api/admin'
import { assignOrder, getOrder, listOrders, reassignOrder } from '../../api/orders'
import { categoryLabel, statusLabel, statusType } from '../../utils/format'

const route = useRoute()
const router = useRouter()
const keyword = ref('')
const page = ref(1)
const pageSize = 10
const total = ref(0)
const orders = ref([])
const loading = ref(false)

const statusFilter = ref('assigned')
const allOrders = ref([])
const allLoading = ref(false)

const workers = ref([])
const assignVisible = ref(false)
const assignLoading = ref(false)
const selectedWorker = ref(null)
const currentOrder = ref(null)
const isReassign = ref(false)

const autoEnabled = ref(true)
const batchLoading = ref(false)

const timeoutCount = computed(() => orders.value.filter((o) => o.is_timeout).length)

function buildingNum(building) {
  const m = /(\d+)/.exec(building || '')
  return m ? parseInt(m[1], 10) : null
}

function isAreaMatch(worker) {
  if (!currentOrder.value || !worker.area) return false
  if (worker.area.includes('全校')) return true
  const num = buildingNum(currentOrder.value.building)
  if (num == null) return false
  for (const m of worker.area.matchAll(/(\d+)\s*[-–]\s*(\d+)/g)) {
    if (num >= parseInt(m[1], 10) && num <= parseInt(m[2], 10)) return true
  }
  for (const m of worker.area.matchAll(/(?<![\d-])(\d+)\s*栋/g)) {
    if (parseInt(m[1], 10) === num) return true
  }
  return false
}

const CATEGORY_SPECIALTY = {
  water: '水电维修',
  electric: '水电维修',
  furniture: '家具维修',
  door: '门窗维修',
  network: '网络维护',
  other: '综合维修'
}

function isSpecialtyMatch(worker) {
  if (!currentOrder.value) return true
  return (worker.specialty || '') === (CATEGORY_SPECIALTY[currentOrder.value.category] || '')
}

function rejectedWorkerIds() {
  return new Set((currentOrder.value?.rejected_by || []).map((r) => r.worker_id))
}

function isRejected(worker) {
  return rejectedWorkerIds().has(worker.id)
}

// 默认选中：工种匹配 + 区域就近 + 在手最少，且跳过曾拒单人员
function defaultWorkerId(excludeId) {
  const rejected = rejectedWorkerIds()
  const available = sortedWorkers.value.filter((w) => !w.disabled && w.id !== excludeId)
  const preferred = available.filter((w) => !rejected.has(w.id))
  const pick = preferred[0] || available[0]
  return pick ? pick.id : null
}

function openAssign(row) {
  currentOrder.value = row
  isReassign.value = false
  selectedWorker.value = defaultWorkerId()
  assignVisible.value = true
}

function openReassign(row) {
  currentOrder.value = row
  isReassign.value = true
  selectedWorker.value = defaultWorkerId(row.worker_id)
  assignVisible.value = true
}

const sortedWorkers = computed(() => {
  const matched = workers.value.filter((w) => isSpecialtyMatch(w))
  return [...workers.value]
    .sort((a, b) => {
      const aMatch = isSpecialtyMatch(a) ? 0 : 1
      const bMatch = isSpecialtyMatch(b) ? 0 : 1
      if (aMatch !== bMatch) return aMatch - bMatch
      const aArea = currentOrder.value && isAreaMatch(a) ? 0 : 1
      const bArea = currentOrder.value && isAreaMatch(b) ? 0 : 1
      if (aArea !== bArea) return aArea - bArea
      return (a.active_orders || 0) - (b.active_orders || 0)
    })
    .map((w) => ({ ...w, disabled: matched.length > 0 && !isSpecialtyMatch(w) }))
})

function rowClass({ row }) {
  return row.is_timeout ? 'timeout-row' : ''
}

async function toggleAuto(val) {
  try {
    await updateConfig({ auto_dispatch_enabled: val })
    ElMessage.success(val ? '已开启自动派单：新工单将按类型自动匹配工种' : '已关闭自动派单')
  } catch (e) {
    autoEnabled.value = !val
  }
}

async function doBatchAuto() {
  try {
    await ElMessageBox.confirm(
      '将对工单池中全部待派工单执行自动匹配派单，是否继续？',
      '批量自动派单',
      { type: 'warning', confirmButtonText: '开始派单', cancelButtonText: '取消' }
    )
  } catch (e) {
    return
  }
  batchLoading.value = true
  try {
    const res = await batchAutoDispatch()
    ElMessage.success(res.message)
    await Promise.all([load(), loadAll()])
  } finally {
    batchLoading.value = false
  }
}

function onSearch() {
  page.value = 1
  load()
}

async function load() {
  loading.value = true
  try {
    const res = await listOrders({
      status: 'submitted',
      keyword: keyword.value || undefined,
      page: page.value,
      page_size: pageSize
    })
    orders.value = res.data.list
    total.value = res.data.total
  } finally {
    loading.value = false
  }
}

async function loadAll() {
  allLoading.value = true
  try {
    const res = await listOrders({ status: statusFilter.value, page: 1, page_size: 50 })
    allOrders.value = res.data.list
  } finally {
    allLoading.value = false
  }
}

async function doAssign() {
  if (!selectedWorker.value) {
    ElMessage.warning('请选择维修人员')
    return
  }
  assignLoading.value = true
  try {
    if (isReassign.value) {
      await reassignOrder(currentOrder.value.id, selectedWorker.value)
      ElMessage.success('转派成功')
    } else {
      await assignOrder(currentOrder.value.id, selectedWorker.value)
      ElMessage.success('派单成功')
    }
    assignVisible.value = false
    await Promise.all([load(), loadAll()])
  } finally {
    assignLoading.value = false
  }
}

async function openOrderFromQuery() {
  const orderId = Number(route.query.orderId)
  if (!orderId) return
  try {
    const res = await getOrder(orderId)
    const order = res.data
    if (order.status === 'submitted') {
      openAssign(order)
    } else if (order.status === 'assigned' || order.status === 'repairing') {
      openReassign(order)
    }
  } catch (e) {
    // 请求封装已统一提示错误
  } finally {
    router.replace({ path: route.path, query: {} })
  }
}

onMounted(async () => {
  await Promise.all([load(), loadAll()])
  const [wRes, cRes] = await Promise.all([listWorkers(), getConfig()])
  workers.value = wRes.data
  autoEnabled.value = cRes.data.auto_dispatch_enabled
  await openOrderFromQuery()
})
</script>

<style scoped>
.dispatch-page {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 14px;
}

.toolbar-right {
  display: flex;
  align-items: center;
}

.assign-info {
  margin-bottom: 14px;
}

.worker-option {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.reject-alert {
  margin-bottom: 12px;
}

.reject-line {
  font-size: 13px;
  line-height: 1.8;
}

.timeout-text {
  color: #f56c6c;
  font-weight: 600;
}

:deep(.timeout-row) {
  background: #fef4f4 !important;
}
</style>
