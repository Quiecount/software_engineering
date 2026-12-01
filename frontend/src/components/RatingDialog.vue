<template>
  <el-dialog v-model="visible" title="维修服务评价" width="440px" :close-on-click-modal="false">
    <div class="rate-row">
      <span class="rate-label">响应速度</span>
      <el-rate v-model="form.speed_score" show-text :texts="speedTexts" />
    </div>
    <div class="rate-row">
      <span class="rate-label">维修质量</span>
      <el-rate v-model="form.quality_score" show-text :texts="qualityTexts" />
    </div>
    <el-input
      v-model="form.comment"
      type="textarea"
      :rows="3"
      maxlength="200"
      show-word-limit
      placeholder="说说您对本次维修服务的感受（选填）"
    />
    <template #footer>
      <el-button @click="visible = false">取消</el-button>
      <el-button type="primary" :loading="loading" @click="submit">提交评价</el-button>
    </template>
  </el-dialog>
</template>

<script setup>
import { reactive, ref, watch } from 'vue'
import { ElMessage } from 'element-plus'

import { rateOrder } from '../api/orders'

const props = defineProps({
  orderId: { type: Number, required: true },
  modelValue: { type: Boolean, default: false }
})
const emit = defineEmits(['update:modelValue', 'rated'])

const speedTexts = ['很慢', '较慢', '一般', '较快', '很快']
const qualityTexts = ['很差', '较差', '一般', '较好', '很好']

const visible = ref(false)
const loading = ref(false)
const form = reactive({ speed_score: 5, quality_score: 5, comment: '' })

watch(
  () => props.modelValue,
  (val) => {
    visible.value = val
    if (val) {
      form.speed_score = 5
      form.quality_score = 5
      form.comment = ''
    }
  }
)
watch(visible, (val) => emit('update:modelValue', val))

async function submit() {
  loading.value = true
  try {
    await rateOrder(props.orderId, { ...form })
    ElMessage.success('感谢您的评价！')
    visible.value = false
    emit('rated')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.rate-row {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-bottom: 16px;
}

.rate-label {
  width: 70px;
  color: #606266;
  font-size: 14px;
}
</style>
