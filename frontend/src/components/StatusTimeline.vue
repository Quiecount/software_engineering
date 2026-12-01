<template>
  <div class="timeline-wrap">
    <el-steps :active="activeStep" align-center finish-status="success">
      <el-step v-for="(s, i) in STATUS_STEPS" :key="s" :title="statusLabel(s)" />
    </el-steps>
    <el-timeline class="detail-timeline">
      <el-timeline-item
        v-for="item in progress"
        :key="item.id"
        :timestamp="item.created_at"
        :type="dotType(item.status)"
      >
        <div class="tl-title">{{ PROGRESS_LABEL[item.status] || item.status }}</div>
        <div v-if="item.remark" class="tl-remark">{{ item.remark }}</div>
        <div class="tl-operator text-muted">操作人：{{ item.operator_name }}</div>
      </el-timeline-item>
    </el-timeline>
  </div>
</template>

<script setup>
import { computed } from 'vue'

import { PROGRESS_LABEL, STATUS_STEPS, statusLabel } from '../utils/format'

const props = defineProps({
  order: { type: Object, required: true },
  progress: { type: Array, default: () => [] }
})

const activeStep = computed(() => {
  const idx = STATUS_STEPS.indexOf(props.order.status)
  return idx < 0 ? 0 : idx
})

function dotType(status) {
  const map = { submitted: 'primary', assigned: 'warning', repairing: 'primary', completed: 'success', rated: 'success', rejected: 'danger' }
  return map[status] || 'primary'
}
</script>

<style scoped>
.detail-timeline {
  margin-top: 24px;
  padding-left: 8px;
}

.tl-title {
  font-weight: 600;
  font-size: 14px;
}

.tl-remark {
  color: #606266;
  font-size: 13px;
  margin-top: 2px;
}

.tl-operator {
  margin-top: 2px;
}
</style>
