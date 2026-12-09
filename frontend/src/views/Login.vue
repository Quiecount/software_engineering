<template>
  <div class="landing">
    <!-- 顶部导航 -->
    <header class="nav-bar">
      <div class="brand" @click="scrollTo('top')">
        <span class="brand-logo"><el-icon :size="20"><Tools /></el-icon></span>
        <span class="brand-name">宿舍报修与进度追踪系统</span>
      </div>
      <nav class="nav-links">
        <a @click="scrollTo('features')">产品功能</a>
        <a @click="scrollTo('roles')">三端协同</a>
      </nav>
      <el-button type="primary" round @click="scrollTo('top')">立即登录</el-button>
    </header>

    <!-- Hero：左文案 + 右登录卡 -->
    <section id="top" class="hero hero-gradient">
      <div class="hero-inner">
        <div class="hero-left">
          <div class="pill-badge hero-badge">🏫 校园宿舍后勤服务平台</div>
          <h2 class="hero-title">让宿舍报修<br /><span class="hero-highlight">像点外卖一样简单</span></h2>
          <p class="hero-sub">一键报修 · 智能派单 · 进度实时追踪 · 维修评价闭环<br />学生省心，维修高效，管理透明</p>
          <div class="hero-btns">
            <el-button type="primary" size="large" round class="cta-btn" @click="scrollTo('features')">
              了解产品功能<el-icon style="margin-left: 6px"><ArrowDown /></el-icon>
            </el-button>
            <el-button size="large" round class="ghost-btn" @click="scrollTo('roles')">
              查看三端协同
            </el-button>
          </div>
        </div>
        <div class="login-card">
          <h3>欢迎登录</h3>
          <p class="login-sub">选择角色并输入账号密码</p>
          <el-segmented v-model="role" :options="roleOptions" block class="role-seg" />
          <el-form ref="formRef" :model="form" :rules="rules" size="large" scroll-to-error
                   @keyup.enter="doLogin">
            <el-form-item prop="username">
              <el-input v-model="form.username" placeholder="用户名 / 学号" :prefix-icon="User" />
            </el-form-item>
            <el-form-item prop="password">
              <el-input v-model="form.password" type="password" placeholder="密码" show-password
                        :prefix-icon="Lock" />
            </el-form-item>
            <el-button type="primary" size="large" class="login-btn" :loading="loading" @click="doLogin">
              登 录
            </el-button>
          </el-form>
          <div class="login-extra">
            还没有账号？<router-link to="/register">立即注册</router-link>
          </div>
          <el-divider class="demo-divider">演示账号（点击填充）</el-divider>
          <div class="demo-accounts">
            <el-tag role="button" tabindex="0" @click="fill('admin', 'admin123', 'admin')"
                    @keyup.enter="fill('admin', 'admin123', 'admin')"
                    class="demo-tag" effect="plain" type="primary">管理员</el-tag>
            <el-tag role="button" tabindex="0" @click="fill('worker01', '123456', 'worker')"
                    @keyup.enter="fill('worker01', '123456', 'worker')"
                    class="demo-tag" effect="plain" type="success">维修人员</el-tag>
            <el-tag role="button" tabindex="0" @click="fill('2405001', '123456', 'student')"
                    @keyup.enter="fill('2405001', '123456', 'student')"
                    class="demo-tag" effect="plain" type="warning">学生</el-tag>
          </div>
        </div>
      </div>
    </section>

    <!-- 数据亮点 -->
    <section class="stats-band">
      <div class="stats-inner">
        <div class="stat-item">
          <div class="stat-num">3<span class="stat-unit">分钟</span></div>
          <div class="stat-desc">提交一张报修工单</div>
        </div>
        <div class="stat-item">
          <div class="stat-num">1<span class="stat-unit">分钟</span></div>
          <div class="stat-desc">按工种自动派单到人</div>
        </div>
        <div class="stat-item">
          <div class="stat-num">48<span class="stat-unit">小时</span></div>
          <div class="stat-desc">超时未处理自动预警</div>
        </div>
        <div class="stat-item">
          <div class="stat-num">100<span class="stat-unit">%</span></div>
          <div class="stat-desc">维修进度全程透明</div>
        </div>
      </div>
    </section>

    <!-- 产品功能（左文右图交替） -->
    <section id="features" class="features">
      <div class="section-head-center">
        <div class="pill-badge">产品功能</div>
        <h2>从报修到评价，全流程数字化</h2>
        <p>对标商用售后服务系统「售后宝」的工单派单管理能力，为校园场景深度定制</p>
      </div>

      <div v-for="(f, i) in featureBlocks" :key="f.key" class="feature-block"
           :class="{ reverse: i % 2 === 1 }">
        <div class="feature-text">
          <div class="feature-tag">{{ f.tag }}</div>
          <h3>{{ f.title }}</h3>
          <p class="feature-lead">{{ f.lead }}</p>
          <ul class="feature-list">
            <li v-for="point in f.points" :key="point">
              <el-icon color="#2f6bff"><CircleCheck /></el-icon>{{ point }}
            </li>
          </ul>
        </div>
        <div class="shot-frame">
          <div class="shot-bar"><span /><span /><span /><em>{{ f.shotLabel }}</em></div>
          <div class="shot-body">
            <img v-if="imgs[f.imgKey].ok" :src="imgs[f.imgKey].src"
                 @error="imgs[f.imgKey].ok = false" :alt="f.title" />
            <div v-else class="img-placeholder">
              <el-icon :size="40"><Picture /></el-icon>
              <div class="ph-title">{{ f.phTitle }}</div>
              <div class="ph-file">public/images/{{ imgs[f.imgKey].src.split('/').pop() }}</div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- 三端协同 -->
    <section id="roles" class="roles">
      <div class="section-head-center">
        <div class="pill-badge">三端协同</div>
        <h2>一个系统，三种视角</h2>
        <p>学生、维修人员、管理员各有一套专属工作台</p>
      </div>
      <div class="roles-grid">
        <div v-for="r in roleCards" :key="r.key" class="role-card">
          <div class="shot-frame small">
            <div class="shot-bar"><span /><span /><span /><em>{{ r.shotLabel }}</em></div>
            <div class="shot-body">
              <img v-if="imgs[r.imgKey].ok" :src="imgs[r.imgKey].src"
                   @error="imgs[r.imgKey].ok = false" :alt="r.title" />
              <div v-else class="img-placeholder">
                <el-icon :size="32"><Picture /></el-icon>
                <div class="ph-title">{{ r.phTitle }}</div>
                <div class="ph-file">public/images/{{ imgs[r.imgKey].src.split('/').pop() }}</div>
              </div>
            </div>
          </div>
          <div class="role-icon" :style="{ background: r.bg, color: r.color }">
            <el-icon><component :is="r.icon" /></el-icon>
          </div>
          <h4>{{ r.title }}</h4>
          <p>{{ r.desc }}</p>
        </div>
      </div>
    </section>

    <!-- CTA -->
    <section class="cta-band hero-gradient">
      <h2>准备好让宿舍报修更高效了吗？</h2>
      <p>使用演示账号立即体验完整流程</p>
      <el-button type="primary" size="large" round class="cta-btn" @click="scrollTo('top')">
        立即登录体验
      </el-button>
    </section>

    <!-- 页脚 -->
    <footer class="landing-footer">
      <p>宿舍报修与进度追踪系统 · 软件工程课程实践作品</p>
      <p class="text-muted">Vue 3 + Element Plus + ECharts · Flask + MySQL · 对标售后宝工单派单管理</p>
    </footer>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Lock, User } from '@element-plus/icons-vue'

import { login } from '../api/auth'
import { useUserStore } from '../stores/user'

const router = useRouter()
const userStore = useUserStore()

const role = ref('student')
const roleOptions = [
  { label: '学生', value: 'student' },
  { label: '维修人员', value: 'worker' },
  { label: '管理员', value: 'admin' }
]
const formRef = ref()
const loading = ref(false)
const form = reactive({ username: '', password: '' })
const rules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }]
}

/* 图片位：放入 frontend/public/images/ 对应文件名即自动显示 */
const imgs = reactive({
  dispatch: { src: '/images/login-feature-dispatch.png', ok: true },
  progress: { src: '/images/login-feature-progress.png', ok: true },
  stats: { src: '/images/login-feature-stats.png', ok: true },
  student: { src: '/images/login-role-student.png', ok: true },
  worker: { src: '/images/login-role-worker.png', ok: true },
  admin: { src: '/images/login-role-admin.png', ok: true }
})

const featureBlocks = [
  {
    key: 'dispatch', tag: '智能派单', title: '工单派得快，维修不等待',
    lead: '自动派单、工单池抢单、区域就近派工三通道并行，管理员可随时接管。',
    points: ['按报修类型自动匹配对应工种', '维修人员可从工单池主动抢单', '按楼栋负责区域就近推荐', '超48小时未处理红色预警'],
    imgKey: 'dispatch', shotLabel: '工单调度中心', phTitle: '系统截图占位 · 工单调度页'
  },
  {
    key: 'progress', tag: '进度追踪', title: '维修到哪一步，学生随时看得见',
    lead: '状态时间线全程留痕，材料费用透明公示，完成自动提醒评价。',
    points: ['已提交→派单→维修→完成→评价 五节点时间线', '维修人员实时更新进度备注', '材料明细与费用学生端可见', '完成超3天未评价自动回访提醒'],
    imgKey: 'progress', shotLabel: '工单详情', phTitle: '系统截图占位 · 工单详情页'
  },
  {
    key: 'stats', tag: '数据看板', title: '报修数据一目了然',
    lead: '类型占比、每日趋势、楼栋热度、维修效率四维统计，支持一键导出报表。',
    points: ['报修类型占比饼图与每日趋势折线图', '楼栋报修热度排行柱状图', '维修人员完成率与评分排行', 'Excel 报表一键导出'],
    imgKey: 'stats', shotLabel: '数据统计看板', phTitle: '系统截图占位 · 数据统计页'
  }
]

const roleCards = [
  {
    key: 'student', title: '学生端', desc: '一键报修、进度追踪、知识库自助排查、维修评价',
    imgKey: 'student', shotLabel: '学生首页', phTitle: '截图占位 · 学生端',
    icon: 'User', color: '#2f6bff', bg: '#eaf1ff'
  },
  {
    key: 'worker', title: '维修人员端', desc: '工单池抢单、接单处理、日程日历、工作量统计',
    imgKey: 'worker', shotLabel: '维修工作台', phTitle: '截图占位 · 维修端',
    icon: 'Tools', color: '#10b981', bg: '#e8faf5'
  },
  {
    key: 'admin', title: '管理端', desc: '工单调度、用户管理、公告与知识库、数据看板',
    imgKey: 'admin', shotLabel: '管理概览', phTitle: '截图占位 · 管理端',
    icon: 'DataAnalysis', color: '#8b5cf6', bg: '#f3edff'
  }
]

function scrollTo(id) {
  const el = document.getElementById(id)
  if (el) {
    el.scrollIntoView({ behavior: 'smooth', block: 'start' })
  }
}

function fill(username, password, targetRole) {
  role.value = targetRole
  form.username = username
  form.password = password
}

async function doLogin() {
  await formRef.value.validate()
  loading.value = true
  try {
    const res = await login({ ...form })
    const user = res.data.user
    if (user.role !== role.value) {
      ElMessage.error(`该账号是「${roleOptions.find((r) => r.value === user.role)?.label}」账号，请切换角色后登录`)
      return
    }
    userStore.setAuth(res.data.token, user)
    ElMessage.success('登录成功')
    const home = user.role === 'admin' ? '/admin' : user.role === 'worker' ? '/worker' : '/student'
    router.push(home)
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.landing {
  min-height: 100%;
  background: #f7f9fc;
}

/* 顶部导航 */
.nav-bar {
  position: sticky;
  top: 0;
  z-index: 200;
  height: 64px;
  background: rgba(255, 255, 255, 0.92);
  backdrop-filter: blur(10px);
  box-shadow: 0 1px 0 rgba(0, 0, 0, 0.05);
  display: flex;
  align-items: center;
  padding: 0 40px;
  gap: 40px;
}

.brand {
  display: flex;
  align-items: center;
  gap: 10px;
  cursor: pointer;
}

.brand-logo {
  width: 34px;
  height: 34px;
  border-radius: 10px;
  background: linear-gradient(135deg, #2f6bff, #5a85ff);
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 800;
}

.brand-name {
  font-size: 16px;
  font-weight: 800;
  background: linear-gradient(90deg, #2f6bff, #5a85ff);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
  white-space: nowrap;
}

.nav-links {
  flex: 1;
  display: flex;
  gap: 28px;
}

.nav-links a {
  color: #4b5563;
  font-size: 14px;
  cursor: pointer;
  transition: color 0.2s;
}

.nav-links a:hover {
  color: #2f6bff;
}

/* Hero */
.hero {
  border-radius: 0;
  padding: 56px 48px 64px;
}

.hero-inner {
  max-width: 1180px;
  margin: 0 auto;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 40px;
}

.hero-left {
  flex: 1;
  min-width: 0;
}

.hero-badge {
  background: rgba(255, 255, 255, 0.18);
  color: #eaf1ff;
}

.hero-title {
  font-size: 38px;
  line-height: 1.3;
  font-weight: 800;
  margin: 18px 0 14px;
}

.hero-highlight {
  background: linear-gradient(90deg, #ffe29a, #ffd166);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
}

.hero-sub {
  opacity: 0.9;
  font-size: 15px;
  line-height: 1.9;
  margin-bottom: 28px;
}

.hero-btns {
  display: flex;
  gap: 14px;
}

.cta-btn {
  font-weight: 700;
  box-shadow: 0 8px 20px rgba(21, 46, 105, 0.35);
}

.ghost-btn {
  background: rgba(255, 255, 255, 0.16);
  border-color: rgba(255, 255, 255, 0.45);
  color: #fff;
}

.ghost-btn:hover {
  background: rgba(255, 255, 255, 0.28);
  border-color: #fff;
  color: #fff;
}

/* 登录卡 */
.login-card {
  width: 400px;
  flex-shrink: 0;
  background: #fff;
  border-radius: 18px;
  padding: 30px 32px 22px;
  box-shadow: 0 24px 60px rgba(13, 40, 92, 0.35);
}

.login-card h3 {
  font-size: 22px;
  color: #1a2233;
}

.login-sub {
  color: #909399;
  font-size: 13px;
  margin: 6px 0 18px;
}

.role-seg {
  margin-bottom: 20px;
}

.login-btn {
  width: 100%;
  margin-top: 4px;
  letter-spacing: 4px;
  font-weight: 700;
}

.login-extra {
  margin-top: 14px;
  text-align: center;
  color: #909399;
  font-size: 13px;
}

.login-extra a {
  color: #2f6bff;
  text-decoration: none;
  font-weight: 600;
}

.demo-divider {
  margin: 14px 0 10px;
}

.demo-divider :deep(.el-divider__text) {
  font-size: 12px;
  color: #909399;
}

.demo-accounts {
  display: flex;
  justify-content: center;
  gap: 10px;
}

.demo-tag {
  cursor: pointer;
}

/* 数据亮点 */
.stats-band {
  background: #fff;
  padding: 44px 40px;
}

.stats-inner {
  max-width: 1080px;
  margin: 0 auto;
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 24px;
}

.stat-item {
  text-align: center;
}

.stat-num {
  font-size: 44px;
  font-weight: 800;
  background: linear-gradient(90deg, #2f6bff, #5a85ff);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
  line-height: 1.1;
}

.stat-unit {
  font-size: 18px;
  margin-left: 2px;
}

.stat-desc {
  color: #606266;
  font-size: 14px;
  margin-top: 6px;
}

/* 区块标题 */
.section-head-center {
  text-align: center;
  margin-bottom: 44px;
}

.section-head-center h2 {
  font-size: 28px;
  font-weight: 800;
  color: #1a2233;
  margin: 14px 0 10px;
}

.section-head-center p {
  color: #909399;
  font-size: 14px;
}

/* 功能区块 */
.features {
  max-width: 1080px;
  margin: 0 auto;
  padding: 64px 32px 24px;
}

.feature-block {
  display: flex;
  align-items: center;
  gap: 56px;
  margin-bottom: 64px;
}

.feature-block.reverse {
  flex-direction: row-reverse;
}

.feature-text {
  flex: 1;
}

.feature-tag {
  display: inline-block;
  background: #eaf1ff;
  color: #2f6bff;
  font-size: 13px;
  font-weight: 700;
  border-radius: 999px;
  padding: 4px 16px;
  margin-bottom: 14px;
}

.feature-text h3 {
  font-size: 24px;
  font-weight: 800;
  color: #1a2233;
  margin-bottom: 10px;
}

.feature-lead {
  color: #606266;
  font-size: 14px;
  margin-bottom: 18px;
  line-height: 1.8;
}

.feature-list {
  list-style: none;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.feature-list li {
  display: flex;
  align-items: center;
  gap: 8px;
  color: #4b5563;
  font-size: 14px;
}

/* 截图框（浏览器样式） */
.shot-frame {
  flex: 1;
  min-width: 0;
  background: #fff;
  border-radius: 14px;
  box-shadow: 0 20px 50px rgba(30, 60, 140, 0.14);
  overflow: hidden;
  border: 1px solid #eef1f6;
}

.shot-bar {
  height: 38px;
  background: #f1f4f9;
  display: flex;
  align-items: center;
  gap: 7px;
  padding: 0 16px;
}

.shot-bar span {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: #d7dde8;
}

.shot-bar span:nth-child(1) { background: #ff5f57; }
.shot-bar span:nth-child(2) { background: #febc2e; }
.shot-bar span:nth-child(3) { background: #28c840; }

.shot-bar em {
  margin-left: 10px;
  font-style: normal;
  font-size: 12px;
  color: #909399;
  background: #fff;
  border-radius: 999px;
  padding: 2px 14px;
}

.shot-body {
  aspect-ratio: 16 / 10;
  overflow: hidden;
}

.shot-frame.small .shot-body {
  aspect-ratio: 3 / 2;
}

.shot-body img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}

.img-placeholder {
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 8px;
  background:
    linear-gradient(135deg, #f0f5ff 25%, #f7f9fc 25%, #f7f9fc 50%, #f0f5ff 50%, #f0f5ff 75%, #f7f9fc 75%);
  background-size: 24px 24px;
  color: #909399;
}

.ph-title {
  font-size: 14px;
  font-weight: 600;
  color: #6b7280;
}

.ph-file {
  font-size: 12px;
  background: #fff;
  border: 1px dashed #b9c9ff;
  color: #2f6bff;
  border-radius: 6px;
  padding: 3px 12px;
}

/* 三端协同 */
.roles {
  background: #fff;
  padding: 64px 40px 72px;
}

.roles-grid {
  max-width: 1080px;
  margin: 0 auto;
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 28px;
}

.role-card {
  background: #f8f9fc;
  border: 1px solid #eef1f6;
  border-radius: 16px;
  padding: 18px 18px 24px;
  text-align: center;
  transition: transform 0.25s, box-shadow 0.25s;
}

.role-card:hover {
  transform: translateY(-6px);
  box-shadow: 0 16px 36px rgba(30, 60, 140, 0.12);
}

.role-icon {
  width: 46px;
  height: 46px;
  border-radius: 13px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 22px;
  margin: 18px 0 10px;
}

.role-card h4 {
  font-size: 17px;
  font-weight: 800;
  color: #1a2233;
  margin-bottom: 6px;
}

.role-card p {
  color: #6b7280;
  font-size: 13px;
  line-height: 1.7;
}

/* CTA */
.cta-band {
  border-radius: 0;
  text-align: center;
  padding: 60px 32px;
}

.cta-band h2 {
  font-size: 28px;
  font-weight: 800;
  margin-bottom: 10px;
}

.cta-band p {
  opacity: 0.88;
  margin-bottom: 26px;
}

/* 页脚 */
.landing-footer {
  background: #fff;
  text-align: center;
  padding: 28px 20px;
  color: #4b5563;
  font-size: 13px;
}

.landing-footer p {
  margin-bottom: 4px;
}

/* 响应式 */
@media (max-width: 1024px) {
  .hero-inner {
    flex-direction: column;
  }

  .login-card {
    width: 100%;
    max-width: 420px;
  }

  .feature-block,
  .feature-block.reverse {
    flex-direction: column;
    gap: 28px;
  }

  .stats-inner,
  .roles-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 640px) {
  .nav-bar {
    padding: 0 16px;
    gap: 16px;
  }

  .brand-name {
    max-width: 140px;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .nav-bar > .el-button {
    flex-shrink: 0;
  }

  .stats-inner,
  .roles-grid {
    grid-template-columns: 1fr;
  }

  .nav-links {
    display: none;
  }

  .hero {
    padding: 36px 20px 48px;
  }

  .hero-title {
    font-size: 28px;
  }
}
</style>
