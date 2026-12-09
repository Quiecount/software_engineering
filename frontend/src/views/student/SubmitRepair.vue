<template>
  <div class="submit-page page-card">
    <div class="page-title">一键报修</div>
    <p class="text-muted desc">请填写报修信息，提交后管理员将尽快派发维修人员上门处理</p>

    <el-form ref="formRef" :model="form" :rules="rules" label-width="100px" scroll-to-error
             class="repair-form">
      <div class="form-section">报修信息</div>
      <el-form-item label="报修类型" prop="category">
        <div class="cat-grid">
          <div
            v-for="c in categories"
            :key="c.value"
            class="cat-item"
            :class="{ active: form.category === c.value }"
            :style="{ '--cat-color': c.color }"
            @click="form.category = c.value"
          >
            <span class="cat-icon" :style="{ background: c.bg, color: c.color }">{{ c.icon }}</span>
            <span class="cat-label">{{ c.label }}</span>
            <el-icon v-if="form.category === c.value" class="cat-check"><CircleCheckFilled /></el-icon>
          </div>
        </div>
      </el-form-item>
      <el-form-item label="楼栋房间" prop="building">
        <div class="room-row">
          <el-input v-model="form.building" placeholder="楼栋号，如：3栋" style="width: 160px">
            <template #prefix><el-icon><OfficeBuilding /></el-icon></template>
          </el-input>
          <el-input v-model="form.room" placeholder="房间号，如：302" style="width: 160px">
            <template #prefix><el-icon><House /></el-icon></template>
          </el-input>
        </div>
      </el-form-item>
      <el-form-item label="故障描述" prop="description">
        <el-input
          v-model="form.description"
          type="textarea"
          :rows="4"
          maxlength="500"
          show-word-limit
          placeholder="请详细描述故障情况，方便维修人员提前准备工具和配件"
        />
      </el-form-item>
      <el-form-item label="现场照片">
        <ImageUpload v-model="images" :limit="3" />
      </el-form-item>

      <div class="form-section">预约与提交</div>
      <el-form-item label="预约时段" prop="appointment">
        <el-select v-model="form.appointment" placeholder="选择期望上门时间段" style="width: 280px">
          <el-option v-for="t in timeSlots" :key="t" :label="t" :value="t" />
        </el-select>
      </el-form-item>
      <el-form-item>
        <el-button type="primary" size="large" round class="submit-btn" :loading="loading"
                  @click="confirmSubmit">
          <el-icon style="margin-right: 6px"><Position /></el-icon>提交报修
        </el-button>
      </el-form-item>
    </el-form>

    <el-dialog v-model="confirmVisible" title="确认提交" width="420px">
      <div class="confirm-body">
        <el-icon color="#f59e0b" :size="42"><WarningFilled /></el-icon>
        <p>确认提交本次报修申请吗？</p>
        <p class="text-muted">提交后工单将进入工单池，等待管理员派单</p>
      </div>
      <template #footer>
        <el-button @click="confirmVisible = false">再想想</el-button>
        <el-button type="primary" :loading="loading" @click="doSubmit">确认提交</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="successVisible" title="报修提交成功" width="420px" :show-close="false">
      <div class="confirm-body">
        <el-icon color="#10b981" :size="48"><CircleCheckFilled /></el-icon>
        <p>您的报修工单已提交！</p>
        <div class="order-no-box">工单号：{{ createdOrder?.order_no }}</div>
        <p v-if="submitMessage" class="text-muted">{{ submitMessage }}</p>
        <p class="text-muted">可在「首页-我的报修」中查看处理进度</p>
      </div>
      <template #footer>
        <el-button @click="goHome">返回首页</el-button>
        <el-button type="primary" @click="goDetail">查看工单</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'

import { createOrder, uploadImages } from '../../api/orders'
import ImageUpload from '../../components/ImageUpload.vue'
import { useUserStore } from '../../stores/user'

const router = useRouter()
const userStore = useUserStore()

const categories = [
  { value: 'water', label: '水电维修', icon: '🚰', color: '#2f6bff', bg: '#eaf1ff' },
  { value: 'electric', label: '电路问题', icon: '💡', color: '#f59e0b', bg: '#fff7e6' },
  { value: 'furniture', label: '家具损坏', icon: '🪑', color: '#10b981', bg: '#e8faf5' },
  { value: 'door', label: '门窗问题', icon: '🚪', color: '#8b5cf6', bg: '#f3edff' },
  { value: 'network', label: '网络故障', icon: '📶', color: '#06b6d4', bg: '#e6f8fc' },
  { value: 'other', label: '其他', icon: '🔧', color: '#64748b', bg: '#f1f5f9' }
]
const timeSlots = [
  '工作日 09:00-12:00',
  '工作日 14:00-17:00',
  '工作日 18:00-20:00',
  '周末 09:00-12:00',
  '周末 14:00-17:00'
]

const formRef = ref()
const loading = ref(false)
const confirmVisible = ref(false)
const successVisible = ref(false)
const createdOrder = ref(null)
const images = ref([])
const submitMessage = ref('')

const form = reactive({
  category: '',
  building: userStore.user?.building || '',
  room: userStore.user?.room || '',
  description: '',
  appointment: ''
})

const rules = {
  category: [{ required: true, message: '请选择报修类型', trigger: 'change' }],
  building: [{ required: true, message: '请输入楼栋号', trigger: 'blur' }],
  room: [{ required: true, message: '请输入房间号', trigger: 'blur' }],
  description: [
    { required: true, message: '请填写故障描述', trigger: 'blur' },
    { min: 5, message: '描述至少5个字', trigger: 'blur' }
  ]
}

async function confirmSubmit() {
  await formRef.value.validate()
  confirmVisible.value = true
}

async function doSubmit() {
  loading.value = true
  try {
    const res = await createOrder({ ...form })
    const files = images.value.map((f) => f.raw).filter(Boolean)
    let imageTip = ''
    if (files.length) {
      try {
        await uploadImages(res.data.id, files, 'report')
      } catch (e) {
        imageTip = '工单已提交，但报修图片上传失败，请稍后在工单详情中联系维修人员'
      }
    }
    createdOrder.value = res.data
    submitMessage.value = res.message || ''
    confirmVisible.value = false
    successVisible.value = true
    if (imageTip) {
      ElMessage.warning(imageTip)
    }
  } finally {
    loading.value = false
  }
}

function goHome() {
  successVisible.value = false
  router.push('/student')
}

function goDetail() {
  successVisible.value = false
  router.push(`/student/orders/${createdOrder.value.id}`)
}
</script>

<style scoped>
.desc {
  margin-bottom: 24px;
}

.form-section {
  font-size: 15px;
  font-weight: 700;
  color: #1a2233;
  margin: 4px 0 18px;
  padding-left: 10px;
  border-left: 4px solid #2f6bff;
  line-height: 1.2;
}

.form-section + .el-form-item {
  margin-top: 0;
}

.cat-grid {
  display: grid;
  grid-template-columns: repeat(3, 150px);
  gap: 12px;
}

.cat-item {
  position: relative;
  border: 1.5px solid #e4e7ed;
  border-radius: 12px;
  padding: 14px 0 12px;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  font-size: 13px;
  color: #606266;
  transition: all 0.2s;
}

.cat-item:hover {
  border-color: #b9c9ff;
  transform: translateY(-2px);
  box-shadow: 0 6px 14px rgba(47, 107, 255, 0.1);
}

.cat-item.active {
  border-color: var(--cat-color);
  background: #fff;
  color: var(--cat-color);
  font-weight: 700;
  box-shadow: 0 6px 16px rgba(47, 107, 255, 0.14);
}

.cat-icon {
  font-size: 26px;
  width: 44px;
  height: 44px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.cat-check {
  position: absolute;
  top: 6px;
  right: 6px;
  color: var(--cat-color);
  font-size: 16px;
}

.room-row {
  display: flex;
  gap: 12px;
}

.submit-btn {
  padding: 0 32px;
  font-weight: 700;
  box-shadow: 0 8px 18px rgba(47, 107, 255, 0.3);
}

.confirm-body {
  text-align: center;
  padding: 8px 0;
}

.confirm-body p {
  margin-top: 12px;
  font-size: 15px;
}

.order-no-box {
  margin: 12px auto;
  background: #f0f7ff;
  color: #2f6bff;
  font-weight: 700;
  padding: 10px 18px;
  border-radius: 8px;
  display: inline-block;
}

@media (max-width: 768px) {
  .cat-grid {
    grid-template-columns: repeat(2, 1fr);
  }

  .repair-form :deep(.el-form-item) {
    display: block;
  }

  .repair-form :deep(.el-form-item__label) {
    width: auto !important;
    text-align: left;
  }

  .repair-form :deep(.el-form-item__content) {
    margin-left: 0 !important;
  }

  .room-row {
    flex-direction: column;
  }

  .room-row .el-input,
  .repair-form :deep(.el-select) {
    width: 100% !important;
  }

  .repair-form :deep(.el-upload--picture-card),
  .repair-form :deep(.el-upload-list--picture-card .el-upload-list__item) {
    width: 96px;
    height: 96px;
  }
}
</style>
