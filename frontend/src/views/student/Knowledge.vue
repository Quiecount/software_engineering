<template>
  <div class="knowledge-page" v-loading="loading">
    <div class="k-hero hero-gradient">
      <div>
        <div class="pill-badge k-badge">📚 报修知识库</div>
        <h2 class="k-title">常见故障，先自助排查</h2>
        <p class="k-sub">按类别查看排查指南，部分小问题可以自己快速解决，省去等待时间</p>
      </div>
      <div class="k-hero-icon">🧰</div>
    </div>

    <div class="page-card">
      <div class="filter-row">
        <el-radio-group v-model="category">
          <el-radio-button value="">全部</el-radio-button>
          <el-radio-button v-for="(c, key) in CATEGORY_MAP" :key="key" :value="key">
            {{ c.icon }} {{ c.label }}
          </el-radio-button>
        </el-radio-group>
        <el-input v-model="keyword" placeholder="搜索标题" style="width: 220px" clearable />
      </div>

      <div v-if="filtered.length" class="k-list">
        <div v-for="k in filtered" :key="k.id" class="k-item"
             :style="{ '--cat-color': CATEGORY_MAP[k.category]?.color || '#909399' }"
             @click="openDetail(k)">
          <div class="k-icon" :style="{
            background: CATEGORY_MAP[k.category]?.color + '1a',
            color: CATEGORY_MAP[k.category]?.color
          }">
            {{ CATEGORY_MAP[k.category]?.icon || '🔧' }}
          </div>
          <div class="k-main">
            <div class="k-title-line">
              <span class="k-title-text">{{ k.title }}</span>
              <span class="k-cat-tag" :style="{
                color: CATEGORY_MAP[k.category]?.color,
                background: CATEGORY_MAP[k.category]?.color + '14'
              }">
                {{ categoryLabel(k.category) }}
              </span>
            </div>
            <div class="k-preview">{{ k.content }}</div>
            <div class="text-muted">更新于 {{ k.updated_at }}</div>
          </div>
          <el-icon class="k-arrow"><ArrowRight /></el-icon>
        </div>
      </div>
      <Empty v-else text="该类别下暂无知识条目" />
    </div>

    <!-- 详情：侧边抽屉，分类主题色 -->
    <el-drawer v-model="drawerVisible" :with-header="false" size="480px" class="k-drawer">
      <div v-if="current.id" class="k-detail">
        <div class="k-detail-head" :style="{ background: headGradient }">
          <div class="k-detail-icon">{{ CATEGORY_MAP[current.category]?.icon || '🔧' }}</div>
          <div class="k-detail-title">{{ current.title }}</div>
          <div class="k-detail-meta">
            {{ categoryLabel(current.category) }} · 发布人：{{ current.creator_name }} · {{ current.updated_at }}
          </div>
          <el-icon class="k-close" @click="drawerVisible = false"><Close /></el-icon>
        </div>
        <div class="k-detail-body">{{ current.content }}</div>
        <div class="k-detail-foot">
          <div class="text-muted">按指南操作仍无法解决？提交报修，维修人员会尽快上门</div>
          <div class="k-foot-btns">
            <el-button round @click="drawerVisible = false">知道了</el-button>
            <el-button type="primary" round @click="goSubmit">
              <el-icon style="margin-right: 4px"><Promotion /></el-icon>仍需报修
            </el-button>
          </div>
        </div>
      </div>
    </el-drawer>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'

import { listKnowledge } from '../../api/knowledge'
import Empty from '../../components/Empty.vue'
import { CATEGORY_MAP, categoryLabel } from '../../utils/format'

const router = useRouter()
const list = ref([])
const category = ref('')
const keyword = ref('')
const drawerVisible = ref(false)
const current = ref({})
const loading = ref(true)

const CATEGORY_GRADIENT = {
  water: 'linear-gradient(120deg, #1d4ed8, #5a85ff)',
  electric: 'linear-gradient(120deg, #d97706, #fbbf24)',
  furniture: 'linear-gradient(120deg, #047857, #34d399)',
  door: 'linear-gradient(120deg, #6d28d9, #a78bfa)',
  network: 'linear-gradient(120deg, #0891b2, #22d3ee)',
  other: 'linear-gradient(120deg, #475569, #94a3b8)'
}

const filtered = computed(() =>
  list.value.filter((k) => {
    const catOk = !category.value || k.category === category.value
    const kwOk = !keyword.value || k.title.includes(keyword.value)
    return catOk && kwOk
  })
)

const headGradient = computed(() => CATEGORY_GRADIENT[current.value.category] || CATEGORY_GRADIENT.other)

function openDetail(k) {
  current.value = k
  drawerVisible.value = true
}

function goSubmit() {
  drawerVisible.value = false
  router.push('/student/submit')
}

onMounted(async () => {
  try {
    const res = await listKnowledge()
    list.value = res.data
  } finally {
    loading.value = false
  }
})
</script>

<style scoped>
.k-hero {
  padding: 30px 36px;
  margin-bottom: 16px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.k-badge {
  background: rgba(255, 255, 255, 0.18);
  color: #eaf1ff;
}

.k-hero .k-title {
  font-size: 24px;
  font-weight: 800;
  margin: 12px 0 8px;
  color: #fff;
}

.k-sub {
  font-size: 13px;
  opacity: 0.88;
  color: #fff;
}

.k-hero-icon {
  font-size: 56px;
  filter: drop-shadow(0 8px 16px rgba(0, 0, 0, 0.2));
}

.filter-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
  flex-wrap: wrap;
  gap: 10px;
}

.k-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.k-item {
  display: flex;
  align-items: center;
  gap: 14px;
  background: #fff;
  border: 1px solid #eef1f6;
  border-left: 4px solid var(--cat-color);
  border-radius: 12px;
  padding: 14px 16px;
  cursor: pointer;
  transition: transform 0.2s, box-shadow 0.2s;
}

.k-item:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 20px rgba(30, 60, 140, 0.1);
}

.k-icon {
  font-size: 24px;
  width: 46px;
  height: 46px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.k-main {
  flex: 1;
  min-width: 0;
}

.k-title-line {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 4px;
}

.k-title-text {
  font-weight: 700;
  font-size: 14.5px;
}

.k-cat-tag {
  font-size: 12px;
  border-radius: 999px;
  padding: 2px 10px;
  flex-shrink: 0;
}

.k-preview {
  color: #909399;
  font-size: 12.5px;
  margin-bottom: 4px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.k-arrow {
  color: #c0c4cc;
}

/* 抽屉详情 */
.k-drawer :deep(.el-drawer__body) {
  padding: 0;
}

.k-detail {
  display: flex;
  flex-direction: column;
  height: 100%;
}

.k-detail-head {
  color: #fff;
  padding: 28px 26px 22px;
  position: relative;
}

.k-detail-icon {
  font-size: 40px;
  margin-bottom: 10px;
}

.k-detail-title {
  font-size: 19px;
  font-weight: 800;
  line-height: 1.5;
  margin-bottom: 8px;
  padding-right: 30px;
}

.k-detail-meta {
  font-size: 12px;
  opacity: 0.85;
}

.k-close {
  position: absolute;
  top: 18px;
  right: 18px;
  font-size: 20px;
  cursor: pointer;
  opacity: 0.8;
}

.k-close:hover {
  opacity: 1;
}

.k-detail-body {
  flex: 1;
  white-space: pre-wrap;
  line-height: 2;
  color: #303133;
  font-size: 14px;
  padding: 22px 26px;
  overflow-y: auto;
}

.k-detail-foot {
  padding: 16px 26px 22px;
  border-top: 1px solid #f0f2f5;
}

.k-foot-btns {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  margin-top: 12px;
}
</style>
