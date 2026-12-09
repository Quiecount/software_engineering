<template>
  <div class="stats-page" v-loading="loading">
    <div class="charts-grid">
      <div class="page-card">
        <div class="page-title">报修类型占比</div>
        <div ref="pieRef" class="chart" />
      </div>
      <div class="page-card">
        <div class="page-title">每日报修趋势（近14天）</div>
        <div ref="lineRef" class="chart" />
      </div>
      <div class="page-card">
        <div class="page-title">楼栋报修热度排行</div>
        <div ref="barRef" class="chart" />
      </div>
      <div class="page-card">
        <div class="page-title">维修效率分析</div>
        <div ref="gaugeRef" class="chart" />
      </div>
    </div>

    <div class="page-card">
      <div class="toolbar">
        <div class="page-title" style="margin-bottom: 0">维修人员效率排行</div>
        <el-button type="success" @click="doExport">
          <el-icon style="margin-right: 6px"><Download /></el-icon>导出 Excel 报表
        </el-button>
      </div>
      <el-table :data="efficiency" stripe>
        <el-table-column type="index" label="排名" width="70" />
        <el-table-column prop="name" label="维修人员" width="110" />
        <el-table-column prop="specialty" label="工种" width="110" />
        <el-table-column prop="total_orders" label="总接单" width="90" />
        <el-table-column prop="completed" label="完成数" width="90" />
        <el-table-column label="完成率" width="130">
          <template #default="{ row }">
            <el-progress :percentage="row.completion_rate" :stroke-width="10"
                         :color="row.completion_rate >= 80 ? '#10b981' : '#f59e0b'" />
          </template>
        </el-table-column>
        <el-table-column label="平均评分" width="120">
          <template #default="{ row }">
            <el-rate :model-value="row.avg_score || 0" disabled size="small" />
            <span class="text-muted" style="margin-left: 4px">{{ row.avg_score ?? '—' }}</span>
          </template>
        </el-table-column>
        <el-table-column label="平均响应" width="100">
          <template #default="{ row }">{{ row.avg_response_hours != null ? row.avg_response_hours + 'h' : '—' }}</template>
        </el-table-column>
        <el-table-column label="平均完成" width="100">
          <template #default="{ row }">{{ row.avg_repair_hours != null ? row.avg_repair_hours + 'h' : '—' }}</template>
        </el-table-column>
      </el-table>
    </div>
  </div>
</template>

<script setup>
import { onBeforeUnmount, onMounted, ref } from 'vue'
import { BarChart, GaugeChart, LineChart, PieChart } from 'echarts/charts'
import { GridComponent, LegendComponent, TooltipComponent } from 'echarts/components'
import * as echarts from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'

import request from '../../utils/request'
import { statsBuilding, statsCategory, statsDaily, statsEfficiency } from '../../api/admin'

echarts.use([
  BarChart,
  GaugeChart,
  LineChart,
  PieChart,
  GridComponent,
  LegendComponent,
  TooltipComponent,
  CanvasRenderer
])

const pieRef = ref()
const lineRef = ref()
const barRef = ref()
const gaugeRef = ref()
const efficiency = ref([])
const charts = []
const loading = ref(true)

function renderChart(el, option) {
  const chart = echarts.init(el)
  chart.setOption(option)
  charts.push(chart)
  return chart
}

async function doExport() {
  const resp = await request.get('/admin/statistics/export', { responseType: 'blob' })
  const disposition = resp.headers && resp.headers['content-disposition']
  let filename = '宿舍报修统计报表.xlsx'
  if (disposition) {
    const match = disposition.match(/filename\*?=(?:UTF-8''|")?([^";]+)/i)
    if (match) {
      try {
        filename = decodeURIComponent(match[1].replace(/"/g, ''))
      } catch (e) {
        filename = match[1].replace(/"/g, '')
      }
    }
  }
  const url = URL.createObjectURL(
    new Blob([resp.data], {
      type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    })
  )
  const a = document.createElement('a')
  a.href = url
  a.download = filename
  a.click()
  URL.revokeObjectURL(url)
}

onMounted(async () => {
  const [catRes, dailyRes, buildRes, effRes] = await Promise.all([
    statsCategory(),
    statsDaily(14),
    statsBuilding(),
    statsEfficiency()
  ]).finally(() => {
    loading.value = false
  })
  efficiency.value = effRes.data

  const avgScoreData = effRes.data.filter((e) => e.avg_score != null)
  const avgAll = avgScoreData.length
    ? (avgScoreData.reduce((s, e) => s + e.avg_score, 0) / avgScoreData.length).toFixed(1)
    : 0

  renderChart(pieRef.value, {
    tooltip: { trigger: 'item', formatter: '{b}: {c}单 ({d}%)' },
    legend: { bottom: 0, icon: 'circle' },
    color: ['#2f6bff', '#10b981', '#8b5cf6', '#06b6d4', '#f59e0b', '#909399'],
    series: [{
      type: 'pie',
      radius: ['42%', '68%'],
      center: ['50%', '44%'],
      itemStyle: { borderRadius: 6, borderColor: '#fff', borderWidth: 2 },
      label: { show: false },
      data: catRes.data
    }]
  })

  renderChart(lineRef.value, {
    tooltip: { trigger: 'axis' },
    grid: { left: 40, right: 20, top: 20, bottom: 30 },
    xAxis: { type: 'category', data: dailyRes.data.map((d) => d.date), boundaryGap: false },
    yAxis: { type: 'value', minInterval: 1 },
    series: [{
      type: 'line',
      smooth: true,
      data: dailyRes.data.map((d) => d.count),
      areaStyle: { color: 'rgba(47,107,255,0.12)' },
      lineStyle: { color: '#2f6bff', width: 2.5 },
      itemStyle: { color: '#2f6bff' }
    }]
  })

  renderChart(barRef.value, {
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
    grid: { left: 40, right: 20, top: 20, bottom: 30 },
    xAxis: { type: 'category', data: buildRes.data.map((b) => b.building) },
    yAxis: { type: 'value', minInterval: 1 },
    series: [{
      type: 'bar',
      barWidth: 22,
      data: buildRes.data.map((b) => b.count),
      itemStyle: {
        borderRadius: [6, 6, 0, 0],
        color: {
          type: 'linear',
          x: 0,
          y: 0,
          x2: 0,
          y2: 1,
          colorStops: [
            { offset: 0, color: '#5a85ff' },
            { offset: 1, color: '#2f6bff' }
          ]
        }
      }
    }]
  })

  renderChart(gaugeRef.value, {
    series: [{
      type: 'gauge',
      min: 0,
      max: 5,
      center: ['50%', '58%'],
      radius: '88%',
      progress: { show: true, width: 14, itemStyle: { color: '#10b981' } },
      axisLine: { lineStyle: { width: 14, color: [[1, '#eef1f6']] } },
      axisTick: { show: false },
      splitLine: { show: false },
      axisLabel: { show: false },
      pointer: { show: false },
      anchor: { show: false },
      detail: {
        valueAnimation: true,
        fontSize: 30,
        fontWeight: 700,
        color: '#10b981',
        offsetCenter: [0, '-5%'],
        formatter: '{value}'
      },
      title: { offsetCenter: [0, '35%'], fontSize: 13, color: '#909399' },
      data: [{ value: avgAll, name: '整体满意度（5分制）' }]
    }]
  })

  window.addEventListener('resize', handleResize)
})

function handleResize() {
  charts.forEach((c) => c.resize())
}

onBeforeUnmount(() => {
  window.removeEventListener('resize', handleResize)
  charts.forEach((c) => c.dispose())
})
</script>

<style scoped>
.stats-page {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.charts-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 16px;
}

.chart {
  height: 280px;
}

.toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 14px;
}

@media (max-width: 1100px) {
  .charts-grid {
    grid-template-columns: 1fr;
  }
}
</style>
