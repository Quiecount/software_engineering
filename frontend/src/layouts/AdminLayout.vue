<template>
  <div class="admin-layout">
    <aside class="sidebar">
      <div class="brand">
        <span class="brand-logo"><el-icon :size="18"><Tools /></el-icon></span>
        <span class="brand-name">宿舍报修管理端</span>
      </div>
      <el-menu :default-active="activeMenu" router class="side-menu" background-color="#0f1e3d"
               text-color="#9aa8c7" active-text-color="#ffffff">
        <el-menu-item index="/admin">
          <el-icon><DataAnalysis /></el-icon><span>数据概览</span>
        </el-menu-item>
        <el-menu-item index="/admin/dispatch">
          <el-icon><Tickets /></el-icon><span>工单调度</span>
        </el-menu-item>
        <el-menu-item index="/admin/users">
          <el-icon><User /></el-icon><span>用户管理</span>
        </el-menu-item>
        <el-menu-item index="/admin/workers">
          <el-icon><Tools /></el-icon><span>维修人员管理</span>
        </el-menu-item>
        <el-menu-item index="/admin/announcements">
          <el-icon><Bell /></el-icon><span>公告管理</span>
        </el-menu-item>
        <el-menu-item index="/admin/knowledge">
          <el-icon><Reading /></el-icon><span>知识库管理</span>
        </el-menu-item>
        <el-menu-item index="/admin/statistics">
          <el-icon><TrendCharts /></el-icon><span>数据统计</span>
        </el-menu-item>
      </el-menu>
    </aside>
    <div class="main">
      <header class="topbar">
        <div class="page-name">{{ route.meta.title }}</div>
        <el-dropdown @command="onCommand">
          <span class="user-info">
            <el-avatar :size="30" style="background: #2f6bff">{{ user?.name?.charAt(0) }}</el-avatar>
            <span class="user-name">{{ user?.name }}</span>
            <el-icon><ArrowDown /></el-icon>
          </span>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item command="logout">退出登录</el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </header>
      <main class="content">
        <router-view />
      </main>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'

import { useUserStore } from '../stores/user'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()
const user = userStore.user

const activeMenu = computed(() => {
  if (route.path.startsWith('/admin/orders/')) {
    return '/admin/dispatch'
  }
  return route.path
})

function onCommand(cmd) {
  if (cmd === 'logout') {
    userStore.logout()
    ElMessage.success('已退出登录')
    router.push('/login')
  }
}
</script>

<style scoped>
.admin-layout {
  display: flex;
  min-height: 100%;
}

.sidebar {
  width: 220px;
  background: #0f1e3d;
  flex-shrink: 0;
  display: flex;
  flex-direction: column;
}

.brand {
  height: 60px;
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 0 16px;
}

.brand-logo {
  width: 32px;
  height: 32px;
  border-radius: 8px;
  background: linear-gradient(135deg, #2f6bff, #5a85ff);
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 700;
  flex-shrink: 0;
}

.brand-name {
  color: #fff;
  font-size: 15px;
  font-weight: 600;
  white-space: nowrap;
}

.side-menu {
  border-right: none;
  flex: 1;
}

.side-menu :deep(.el-menu-item.is-active) {
  background: #2f6bff !important;
  border-radius: 8px;
  margin: 0 8px;
  padding-left: 20px !important;
}

.side-menu :deep(.el-menu-item) {
  margin: 0 8px;
  border-radius: 8px;
}

.side-menu :deep(.el-menu-item:hover) {
  background: #1a2c55;
}

.main {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.topbar {
  height: 60px;
  background: #fff;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.06);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 28px;
  position: sticky;
  top: 0;
  z-index: 100;
}

.page-name {
  font-size: 16px;
  font-weight: 600;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
}

.user-name {
  font-size: 14px;
  color: #303133;
}

.content {
  padding: 24px 28px 40px;
  flex: 1;
  min-width: 0;
}

@media (max-width: 1024px) {
  .sidebar {
    width: 64px;
  }

  .brand {
    justify-content: center;
    padding: 0;
  }

  .brand-name {
    display: none;
  }

  .side-menu :deep(.el-menu-item) {
    margin: 4px 6px;
    padding-left: 0 !important;
    justify-content: center;
  }

  .side-menu :deep(.el-menu-item.is-active) {
    padding-left: 0 !important;
  }

  .side-menu :deep(.el-menu-item span) {
    display: none;
  }

  .topbar {
    padding: 0 16px;
  }

  .content {
    padding: 16px;
    overflow-x: auto;
  }
}
</style>
