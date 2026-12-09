<template>
  <div class="register-page">
    <div class="register-card">
      <h2>注册账号</h2>
      <p class="sub">加入宿舍报修与进度追踪系统</p>
      <el-form ref="formRef" :model="form" :rules="rules" label-width="90px" scroll-to-error>
        <el-form-item label="角色" prop="role">
          <el-radio-group v-model="form.role">
            <el-radio value="student">学生</el-radio>
            <el-radio value="worker">维修人员</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="用户名" prop="username">
          <el-input v-model="form.username" :placeholder="form.role === 'student' ? '建议使用学号' : '工号或自定义'" />
        </el-form-item>
        <el-form-item label="密码" prop="password">
          <el-input v-model="form.password" type="password" show-password placeholder="至少6位" />
        </el-form-item>
        <el-form-item label="确认密码" prop="confirm">
          <el-input v-model="form.confirm" type="password" show-password placeholder="再次输入密码" />
        </el-form-item>
        <el-form-item label="姓名" prop="name">
          <el-input v-model="form.name" placeholder="真实姓名" />
        </el-form-item>
        <el-form-item label="联系电话" prop="phone">
          <el-input v-model="form.phone" placeholder="11位手机号" maxlength="11" />
        </el-form-item>
        <template v-if="form.role === 'student'">
          <el-form-item label="楼栋号" prop="building">
            <el-input v-model="form.building" placeholder="如：3栋" />
          </el-form-item>
          <el-form-item label="房间号" prop="room">
            <el-input v-model="form.room" placeholder="如：302" />
          </el-form-item>
        </template>
        <template v-if="form.role === 'worker'">
          <el-form-item label="工种" prop="specialty">
            <el-select v-model="form.specialty" placeholder="选择工种" style="width: 100%">
              <el-option label="水电维修" value="水电维修" />
              <el-option label="家具维修" value="家具维修" />
              <el-option label="门窗维修" value="门窗维修" />
              <el-option label="网络维护" value="网络维护" />
              <el-option label="综合维修" value="综合维修" />
            </el-select>
          </el-form-item>
          <el-form-item label="负责区域">
            <el-input v-model="form.area" placeholder="如：1-4栋（选填）" />
          </el-form-item>
        </template>
        <el-form-item>
          <el-button type="primary" :loading="loading" @click="doRegister">注 册</el-button>
          <el-button @click="$router.push('/login')">返回登录</el-button>
        </el-form-item>
      </el-form>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'

import { register } from '../api/auth'

const router = useRouter()
const formRef = ref()
const loading = ref(false)

const form = reactive({
  role: 'student',
  username: '',
  password: '',
  confirm: '',
  name: '',
  phone: '',
  building: '',
  room: '',
  specialty: '',
  area: ''
})

const rules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码至少6位', trigger: 'blur' }
  ],
  confirm: [
    { required: true, message: '请再次输入密码', trigger: 'blur' },
    {
      validator: (rule, value, callback) => {
        if (value !== form.password) callback(new Error('两次输入的密码不一致'))
        else callback()
      },
      trigger: 'blur'
    }
  ],
  name: [{ required: true, message: '请输入姓名', trigger: 'blur' }],
  phone: [
    { required: true, message: '请输入联系电话', trigger: 'blur' },
    { pattern: /^1[3-9]\d{9}$/, message: '请输入正确的11位手机号', trigger: 'blur' }
  ],
  building: [{ required: true, message: '请输入楼栋号', trigger: 'blur' }],
  room: [{ required: true, message: '请输入房间号', trigger: 'blur' }],
  specialty: [{ required: true, message: '请选择工种', trigger: 'change' }]
}

async function doRegister() {
  await formRef.value.validate()
  loading.value = true
  try {
    await register({ ...form })
    ElMessage.success('注册成功，请登录')
    router.push('/login')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.register-page {
  min-height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #eef4ff 0%, #f5f7fa 100%);
  padding: 32px 16px;
}

.register-card {
  width: 100%;
  max-width: 480px;
  background: #fff;
  border-radius: 16px;
  padding: 32px 36px 24px;
  box-shadow: 0 8px 30px rgba(47, 107, 255, 0.1);
}

.register-card h2 {
  font-size: 24px;
  color: #1a2233;
}

.sub {
  color: #909399;
  margin: 6px 0 22px;
  font-size: 14px;
}
</style>
