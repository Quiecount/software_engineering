<template>
  <div class="admin-home" v-loading="loading">
    <el-alert v-if="data.timeout_count > 0" type="error" show-icon :closable="false"
              style="margin-bottom: 16px">
      <template #title>
        超时预警：有 {{ data.timeout_count }} 个工单超过 48 小时未派单/未接单，
        <el-link type="danger" :underline="false" style="font-size: 13px"
                 @click="$router.push('/admin/dispatch')">立即处理</el-link>
      </template>
    </el-alert>
    <el-alert v-else-if="data.pending_assign > 0" type="warning" show-icon :closable="false"
              style="margin-bottom: 16px"
              :title="`提示：当前有 ${data.pending_assign} 个工单待派单，可前往工单调度处理`" />

    <div class="stats-row">
      <div class="stat-card">
        <div class="stat-icon" style="background: #2f6bff"><el-icon><Tickets /></el-icon></div>
        <div>
          <div class="stat-value">{{ data.today_orders }}</div>
          <div class="stat-label">今日新增报修</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon" style="background: #f59e0b"><el-icon><Bell /></el-icon></div>
        <div>
          <div class="stat-value">{{ data.pending_assign }}</div>
          <div class="stat-label">待派单工单</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon" style="background: #06b6d4"><el-icon><Loading /></el-icon></div>
        <div>
          <div class="stat-value">{{ data.processing }}</div>
          <div class="stat-label">处理中工单</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon" style="background: #10b981"><el-icon><CircleCheck /></el-icon></div>
        <div>
          <div class="stat-value">{{ data.completed }}</div>
          <div class="stat-label">累计完成</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon" style="background: #8b5cf6"><el-icon><Star /></el-icon></div>
        <div>
          <div class="stat-value">{{ data.avg_rating ?? '—' }}</div>
          <div class="stat-label">平均评分</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon" style="background: #f56c6c"><el-icon><Coin /></el-icon></div>
        <div>
          <div class="stat-value">￥{{ data.month_cost ?? '0' }}</div>
          <div class="stat-label">本月材料费用</div>
        </div>
      </div>
    </div>

    <div class="bottom-grid">
      <div class="page-card">
        <div class="page-title">最新工单</div>
        <el-table :data="data.recent_orders" style="width: 100%" class="recent-table"
                  :row-class-name="() => 'clickable-row'" @row-click="goDetail">
          <el-table-column prop="order_no" label="工单号" width="150">
            <template #default="{ row }">
              <span class="order-link">{{ row.order_no }}</span>
            </template>
          </el-table-column>
          <el-table-column prop="student_name" label="报修人" width="90" />
          <el-table-column label="位置" width="110">
            <template #default="{ row }">{{ row.building }} {{ row.room }}</template>
          </el-table-column>
          <el-table-column prop="description" label="描述" show-overflow-tooltip />
          <el-table-column label="状态" width="100">
            <template #default="{ row }">
              <el-tag :type="statusType(row.status)" size="small">{{ statusLabel(row.status) }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="created_at" label="提交时间" width="140" />
          <el-table-column label="操作" width="70" fixed="right">
            <template #default>
              <span class="order-link">详情</span>
            </template>
          </el-table-column>
        </el-table>
      </div>
      <div class="page-card">
        <div class="page-title">快捷操作</div>
        <div class="quick-actions">
          <el-button type="primary" plain size="large" @click="$router.push('/admin/dispatch')">
            <el-icon style="margin-right: 6px"><Tickets /></el-icon>工单调度
          </el-button>
          <el-button type="success" plain size="large" @click="$router.push('/admin/announcements')">
            <el-icon style="margin-right: 6px"><Bell /></el-icon>发布公告
          </el-button>
          <el-button type="warning" plain size="large" @click="$router.push('/admin/statistics')">
            <el-icon style="margin-right: 6px"><TrendCharts /></el-icon>数据统计
          </el-button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'

import { overview } from '../../api/admin'
import { statusLabel, statusType } from '../../utils/format'

const router = useRouter()
const loading = ref(true)

const data = reactive({
  today_orders: 0,
  pending_assign: 0,
  processing: 0,
  completed: 0,
  avg_rating: null,
  recent_orders: [],
  timeout_count: 0,
  unrated_count: 0,
  month_cost: 0
})

function goDetail(row) {
  router.push(`/admin/orders/${row.id}`)
}

onMounted(async () => {
  try {
    const res = await overview()
    Object.assign(data, res.data)
  } finally {
    loading.value = false
  }
})
</script>

<style scoped>
.stats-row {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
  margin-bottom: 20px;
}

.bottom-grid {
  display: grid;
  grid-template-columns: 1fr 300px;
  gap: 16px;
  align-items: start;
}

.quick-actions {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.quick-actions .el-button {
  width: 100%;
  margin-left: 0;
}

.recent-table :deep(.clickable-row) {
  cursor: pointer;
}

.order-link {
  color: #2f6bff;
  font-weight: 600;
}

.order-link:hover {
  text-decoration: underline;
}

@media (max-width: 1100px) {
  .stats-row {
    grid-template-columns: repeat(2, 1fr);
  }

  .bottom-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 640px) {
  .stats-row {
    grid-template-columns: 1fr;
  }

  .stat-card {
    padding: 14px;
    gap: 10px;
  }

  .stat-icon {
    width: 40px;
    height: 40px;
    font-size: 20px;
  }
}
</style>
