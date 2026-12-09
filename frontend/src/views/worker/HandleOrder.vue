<template>
  <div v-if="order" class="handle-page">
    <div class="page-card head-card">
      <div class="status-banner" :style="{ '--banner-color': bannerColor }">
        <div class="banner-left">
          <div class="banner-no">工单号 {{ order.order_no }}</div>
          <div class="banner-status">
            <span class="status-dot" />
            {{ statusLabel(order.status) }}
            <span v-if="order.scheduled_date" class="banner-date">计划上门 {{ order.scheduled_date }}</span>
          </div>
        </div>
        <div v-if="order.status === 'assigned'" class="actions">
          <el-button round class="banner-ghost-btn" @click="rejectVisible = true">拒 单</el-button>
          <el-button type="primary" round @click="acceptVisible = true">接 单</el-button>
        </div>
      </div>
      <el-descriptions :column="2" border class="info-desc">
        <el-descriptions-item label="报修类型">{{ categoryLabel(order.category) }}</el-descriptions-item>
        <el-descriptions-item label="楼栋房间">{{ order.building }} {{ order.room }}</el-descriptions-item>
        <el-descriptions-item label="报修学生">{{ order.student_name }}
          <span class="text-muted" style="margin-left: 6px">{{ order.student_phone || '' }}</span>
        </el-descriptions-item>
        <el-descriptions-item label="预约时段">{{ order.appointment || '未指定' }}</el-descriptions-item>
        <el-descriptions-item label="故障描述" :span="2">{{ order.description }}</el-descriptions-item>
      </el-descriptions>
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
    </div>

    <div v-if="order.status === 'repairing'" class="page-card">
      <div class="section-title">更新维修进度</div>
      <el-input
        v-model="progressRemark"
        type="textarea"
        :rows="3"
        maxlength="300"
        show-word-limit
        placeholder="填写维修方案、当前进展或备注信息，学生可实时看到"
      />
      <el-button type="primary" style="margin-top: 12px" :loading="progressLoading" @click="doProgress">
        提交进度
      </el-button>
    </div>

    <div v-if="order.status === 'repairing'" class="page-card">
      <div class="section-title">标记维修完成</div>
      <el-form label-width="90px" style="max-width: 560px">
        <el-form-item label="维修结果" required>
          <el-input v-model="completeForm.result" type="textarea" :rows="3" maxlength="300"
                    placeholder="描述维修结果，如：已更换水龙头阀芯，测试无漏水" />
        </el-form-item>
        <el-form-item label="使用材料">
          <el-input v-model="completeForm.materials" placeholder="如：阀芯x1、软管x1（选填）" />
        </el-form-item>
        <el-form-item label="材料费用">
          <el-input v-model="completeForm.cost" type="number" min="0" step="0.01"
                    placeholder="本次维修材料费用（元，学生端可见，选填）" />
        </el-form-item>
        <el-form-item label="维修后照片">
          <ImageUpload v-model="repairImages" :limit="3" tip="上传维修后的现场照片，学生可查看（选填）" />
        </el-form-item>
        <el-form-item>
          <el-button type="success" size="large" :loading="completeLoading" @click="confirmComplete">
            完成维修
          </el-button>
        </el-form-item>
      </el-form>
    </div>

    <div v-if="order.rating" class="page-card">
      <div class="section-title">学生评价</div>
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
        <div class="text-muted" style="margin-top: 6px">评价时间：{{ order.rating.created_at }}</div>
      </div>
    </div>

    <div class="page-card">
      <div class="section-title">工单动态</div>
      <el-timeline>
        <el-timeline-item v-for="p in order.progress" :key="p.id" :timestamp="p.created_at">
          <div class="tl-title">{{ PROGRESS_LABEL[p.status] || p.status }}</div>
          <div v-if="p.remark" class="tl-remark">{{ p.remark }}</div>
        </el-timeline-item>
      </el-timeline>
    </div>

    <el-dialog v-model="acceptVisible" title="确认接单" width="440px">
      <el-alert type="info" :closable="false" show-icon style="margin-bottom: 14px"
                :title="`学生期望时段：${order.appointment || '未指定'}`"
                description="请据此选择具体上门日期，接单后将同步到您的日程日历" />
      <el-form label-width="100px">
        <el-form-item label="计划上门日期" required>
          <el-date-picker v-model="acceptForm.scheduled_date" type="date" value-format="YYYY-MM-DD"
                          placeholder="选择计划上门日期" style="width: 100%" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="acceptForm.remark" placeholder="维修方案或备注（选填）" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="acceptVisible = false">取消</el-button>
        <el-button type="primary" :loading="actionLoading" @click="doAccept">确认接单</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="rejectVisible" title="拒单原因" width="440px">
      <el-input v-model="rejectReason" type="textarea" :rows="3" maxlength="200"
                placeholder="请填写拒单原因，工单将退回工单池重新派发" />
      <template #footer>
        <el-button @click="rejectVisible = false">取消</el-button>
        <el-button type="danger" :loading="actionLoading" @click="doReject">确认拒单</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="completeVisible" title="确认完成" width="400px">
      <p style="text-align: center">确认将本工单标记为维修完成吗？</p>
      <template #footer>
        <el-button @click="completeVisible = false">取消</el-button>
        <el-button type="success" :loading="completeLoading" @click="doComplete">确认完成</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'

import { acceptOrder, completeOrder, getOrder, rejectOrder, updateProgress, uploadImages } from '../../api/orders'
import ImageUpload from '../../components/ImageUpload.vue'
import { PROGRESS_LABEL, categoryLabel, statusLabel, statusType } from '../../utils/format'

const route = useRoute()
const order = ref(null)
const actionLoading = ref(false)
const progressLoading = ref(false)
const completeLoading = ref(false)
const rejectVisible = ref(false)
const rejectReason = ref('')
const acceptVisible = ref(false)

function tomorrowStr() {
  const d = new Date()
  d.setDate(d.getDate() + 1)
  const yy = d.getFullYear()
  const mm = String(d.getMonth() + 1).padStart(2, '0')
  const dd = String(d.getDate()).padStart(2, '0')
  return `${yy}-${mm}-${dd}`
}
const acceptForm = reactive({ scheduled_date: tomorrowStr(), remark: '' })
const completeVisible = ref(false)
const progressRemark = ref('')
const repairImages = ref([])
const completeForm = reactive({ result: '', materials: '', cost: '' })

const reportImages = computed(() => (order.value?.images || []).filter((i) => i.type === 'report'))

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

async function doAccept() {
  if (!acceptForm.scheduled_date) {
    ElMessage.warning('请选择计划上门日期')
    return
  }
  actionLoading.value = true
  try {
    await acceptOrder(order.value.id, { ...acceptForm })
    ElMessage.success(`接单成功，计划上门 ${acceptForm.scheduled_date}，已同步日程日历`)
    acceptVisible.value = false
    await loadOrder()
  } finally {
    actionLoading.value = false
  }
}

async function doReject() {
  if (!rejectReason.value.trim()) {
    ElMessage.warning('请填写拒单原因')
    return
  }
  actionLoading.value = true
  try {
    await rejectOrder(order.value.id, rejectReason.value)
    ElMessage.success('已拒单，工单退回工单池')
    rejectVisible.value = false
    await loadOrder()
  } finally {
    actionLoading.value = false
  }
}

async function doProgress() {
  if (!progressRemark.value.trim()) {
    ElMessage.warning('请填写进度说明')
    return
  }
  progressLoading.value = true
  try {
    await updateProgress(order.value.id, progressRemark.value)
    ElMessage.success('进度已更新')
    progressRemark.value = ''
    await loadOrder()
  } finally {
    progressLoading.value = false
  }
}

function confirmComplete() {
  if (!completeForm.result.trim()) {
    ElMessage.warning('请填写维修结果')
    return
  }
  completeVisible.value = true
}

async function doComplete() {
  completeLoading.value = true
  try {
    const files = repairImages.value.map((f) => f.raw).filter(Boolean)
    let imageTip = ''
    if (files.length) {
      try {
        await uploadImages(order.value.id, files, 'repair')
      } catch (e) {
        imageTip = '维修后照片上传失败，工单仍会标记完成；如需补录请联系管理员'
      }
    }
    await completeOrder(order.value.id, { ...completeForm })
    ElMessage.success('已标记维修完成，等待学生评价')
    if (imageTip) {
      ElMessage.warning(imageTip)
    }
    completeVisible.value = false
    await loadOrder()
  } finally {
    completeLoading.value = false
  }
}

onMounted(loadOrder)
</script>

<style scoped>
.handle-page {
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
  opacity: 0.85;
  margin-bottom: 6px;
  letter-spacing: 0.5px;
}

.banner-status {
  font-size: 20px;
  font-weight: 800;
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}

.status-dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: #fff;
  box-shadow: 0 0 0 4px rgba(255, 255, 255, 0.3);
}

.banner-date {
  font-size: 13px;
  font-weight: 600;
  background: rgba(255, 255, 255, 0.2);
  border-radius: 999px;
  padding: 4px 14px;
}

.actions {
  display: flex;
  gap: 10px;
}

.banner-ghost-btn {
  background: rgba(255, 255, 255, 0.16);
  border-color: rgba(255, 255, 255, 0.5);
  color: #fff;
}

.banner-ghost-btn:hover {
  background: rgba(255, 255, 255, 0.28);
  border-color: #fff;
  color: #fff;
}

.info-desc {
  padding: 0 20px 20px;
}

.img-group {
  margin-top: 16px;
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
  width: 110px;
  height: 110px;
  border-radius: 8px;
}

.tl-title {
  font-weight: 600;
  font-size: 14px;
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

.tl-remark {
  color: #606266;
  font-size: 13px;
  margin-top: 2px;
}
</style>
