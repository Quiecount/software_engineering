<template>
  <div class="order-card" :style="{ '--accent': statusColor(order.status) }"
       role="button" tabindex="0"
       @click="$emit('click')"
       @keyup.enter="$emit('click')"
       @keyup.space.prevent="$emit('click')">
    <div class="card-head">
      <span class="order-no">{{ order.order_no }}</span>
      <el-tag :type="statusType(order.status)" size="small" effect="light" round>
        {{ statusLabel(order.status) }}
      </el-tag>
    </div>
    <div class="card-body">
      <div class="card-line">
        <span class="cat-badge">{{ CATEGORY_MAP[order.category]?.icon }} {{ categoryLabel(order.category) }}</span>
        <span class="loc">
          <el-icon><Location /></el-icon>
          {{ order.building }} {{ order.room }}
        </span>
      </div>
      <div class="desc">{{ order.description }}</div>
      <div class="card-foot">
        <span class="text-muted">
          <el-icon><Clock /></el-icon> {{ order.created_at }}
        </span>
        <span v-if="order.worker_name" class="text-muted">
          维修人员：{{ order.worker_name }}
        </span>
        <span v-else-if="order.student_name" class="text-muted">
          报修人：{{ order.student_name }}
        </span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { CATEGORY_MAP, categoryLabel, statusLabel, statusType } from '../utils/format'

defineProps({
  order: { type: Object, required: true }
})
defineEmits(['click'])

function statusColor(status) {
  const map = {
    submitted: '#909399',
    assigned: '#f59e0b',
    repairing: '#2f6bff',
    completed: '#10b981',
    rated: '#10b981'
  }
  return map[status] || '#909399'
}
</script>

<style scoped>
.order-card {
  background: #fff;
  border-radius: 12px;
  padding: 14px 16px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.06);
  cursor: pointer;
  transition: box-shadow 0.2s, transform 0.2s;
  border: 1px solid transparent;
  border-left: 4px solid var(--accent);
}

.order-card:hover {
  box-shadow: 0 6px 16px rgba(47, 107, 255, 0.13);
  transform: translateY(-2px);
}

.card-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.order-no {
  font-weight: 600;
  color: #2f6bff;
  font-size: 14px;
}

.card-line {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 6px;
}

.cat-badge {
  background: var(--brand-light);
  color: var(--brand);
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
  margin-bottom: 8px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.card-foot {
  display: flex;
  gap: 16px;
  align-items: center;
}

.card-foot .text-muted {
  display: inline-flex;
  align-items: center;
  gap: 4px;
}
</style>
