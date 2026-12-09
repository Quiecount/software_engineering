<template>
  <div class="schedule-page">
    <div class="page-card">
      <div class="head-bar">
        <div>
          <div class="pill-badge" style="margin-bottom: 10px">🗓️ 日程排班</div>
          <div class="section-title" style="font-size: 20px">维修日程日历</div>
        </div>
        <div>
          <el-button-group>
            <el-button :type="view === 'day' ? 'primary' : ''" @click="view = 'day'">日</el-button>
            <el-button :type="view === 'week' ? 'primary' : ''" @click="view = 'week'">周</el-button>
            <el-button :type="view === 'month' ? 'primary' : ''" @click="view = 'month'">月</el-button>
          </el-button-group>
        </div>
      </div>
      <p class="text-muted tip">已接单并设定「计划上门日期」的工单会显示在日历中，点击日期可查看当天安排</p>

      <!-- 月视图 -->
      <el-calendar v-if="view === 'month'" v-model="selectedDate">
        <template #date-cell="{ data }">
          <div class="cell" :class="{ selected: data.isSelected }" @click="pickDay(data.day)">
            <div class="cell-day">{{ data.day.split('-')[2] }}</div>
            <div v-for="o in ordersOf(data.day)" :key="o.id" class="cell-event"
                 :class="statusClass(o.status)">
              {{ o.building }}{{ o.room }} {{ categoryLabel(o.category) }}
            </div>
          </div>
        </template>
      </el-calendar>

      <!-- 周视图 -->
      <div v-if="view === 'week'" class="week-grid">
        <div v-for="d in weekDays" :key="d.day" class="week-col"
             :class="{ today: d.day === todayStr, picked: d.day === selectedStr }"
             @click="pickDay(d.day)">
          <div class="week-head">
            <div>{{ d.label }}</div>
            <div class="week-date">{{ d.day.split('-')[2] }}</div>
          </div>
          <div v-for="o in ordersOf(d.day)" :key="o.id" class="cell-event"
               :class="statusClass(o.status)" @click.stop="goOrder(o)">
            {{ o.building }}{{ o.room }}
          </div>
          <div v-if="!ordersOf(d.day).length" class="text-muted week-empty">—</div>
        </div>
      </div>

      <!-- 日视图 -->
      <div v-if="view === 'day'" class="day-view">
        <div class="day-picker">
          <el-date-picker v-model="selectedDate" type="date" value-format="YYYY-MM-DD"
                          placeholder="选择日期" :clearable="false" style="width: 180px" />
          <el-button style="margin-left: 10px" @click="selectedDate = todayStr">回到今天</el-button>
        </div>
        <template v-if="ordersOf(selectedStr).length">
          <el-timeline style="margin-top: 18px; padding-left: 4px">
            <el-timeline-item v-for="o in ordersOf(selectedStr)" :key="o.id"
                              :type="o.status === 'repairing' ? 'primary' : 'warning'"
                              :timestamp="o.appointment || '时段未指定'">
              <div class="day-item" @click="goOrder(o)">
                <div class="day-title">{{ o.order_no }} · {{ o.building }} {{ o.room }}</div>
                <div class="text-muted">{{ categoryLabel(o.category) }} · {{ statusLabel(o.status) }}</div>
                <div class="text-muted desc">{{ o.description }}</div>
              </div>
            </el-timeline-item>
          </el-timeline>
        </template>
        <Empty v-else text="当天暂无上门安排" />
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'

import { getSchedule } from '../../api/orders'
import Empty from '../../components/Empty.vue'
import { categoryLabel, formatDateLocal, statusLabel } from '../../utils/format'

const router = useRouter()
const view = ref('month')
const orders = ref([])
const todayStr = formatDateLocal()
const selectedDate = ref(new Date())

const selectedStr = computed(() => formatDate(selectedDate.value))

function formatDate(d) {
  const dt = typeof d === 'string' ? new Date(d + 'T00:00:00') : new Date(d)
  const y = dt.getFullYear()
  const m = String(dt.getMonth() + 1).padStart(2, '0')
  const day = String(dt.getDate()).padStart(2, '0')
  return `${y}-${m}-${day}`
}

const weekDays = computed(() => {
  const base = new Date(selectedStr.value + 'T00:00:00')
  const monday = new Date(base)
  monday.setDate(base.getDate() - ((base.getDay() + 6) % 7))
  const labels = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
  return Array.from({ length: 7 }, (_, i) => {
    const d = new Date(monday)
    d.setDate(monday.getDate() + i)
    return { day: formatDate(d), label: labels[i] }
  })
})

function ordersOf(day) {
  return orders.value.filter((o) => o.scheduled_date === day)
}

function statusClass(status) {
  return status === 'repairing' ? 'ev-repairing' : 'ev-assigned'
}

function pickDay(day) {
  selectedDate.value = new Date(day + 'T00:00:00')
  view.value = 'day'
}

function goOrder(o) {
  router.push(`/worker/orders/${o.id}`)
}

onMounted(async () => {
  const res = await getSchedule()
  orders.value = res.data
})
</script>

<style scoped>
.head-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 6px;
}

.tip {
  margin-bottom: 14px;
}

.cell {
  min-height: 66px;
  cursor: pointer;
}

.cell-day {
  font-size: 13px;
}

.cell-event {
  margin-top: 3px;
  font-size: 11px;
  border-radius: 4px;
  padding: 1px 5px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.ev-repairing {
  background: #eaf1ff;
  color: #2f6bff;
}

.ev-assigned {
  background: #fdf6ec;
  color: #e6a23c;
}

.week-grid {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  gap: 8px;
}

.week-col {
  background: #f8f9fb;
  border-radius: 10px;
  padding: 10px;
  min-height: 160px;
  cursor: pointer;
  border: 1.5px solid transparent;
}

.week-col.today {
  border-color: #2f6bff;
}

.week-col.picked {
  border-color: #5a85ff;
  background: #f0f5ff;
}

.week-head {
  text-align: center;
  font-size: 12px;
  color: #909399;
  margin-bottom: 8px;
}

.week-date {
  font-size: 18px;
  font-weight: 700;
  color: #303133;
}

.week-empty {
  text-align: center;
  margin-top: 20px;
}

.day-picker {
  display: flex;
  align-items: center;
}

.day-item {
  cursor: pointer;
  background: #f8f9fb;
  border-radius: 8px;
  padding: 10px 14px;
}

.day-item:hover {
  background: #f0f5ff;
}

.day-title {
  font-weight: 600;
  margin-bottom: 2px;
}

.desc {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  max-width: 560px;
}

@media (max-width: 768px) {
  .head-bar {
    flex-direction: column;
    align-items: flex-start;
    gap: 12px;
  }

  .week-grid {
    display: flex;
    gap: 8px;
    overflow-x: auto;
    padding-bottom: 6px;
  }

  .week-col {
    flex: 0 0 112px;
  }

  .day-picker {
    flex-wrap: wrap;
    gap: 8px;
  }

  .day-picker .el-button {
    margin-left: 0 !important;
  }

  .desc {
    max-width: calc(100vw - 96px);
  }
}
</style>
