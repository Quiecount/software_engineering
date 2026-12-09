<template>
  <div class="layout">
    <header class="topbar">
      <div class="brand" @click="$router.push('/student')">
        <span class="brand-logo"><el-icon :size="20"><Tools /></el-icon></span>
        <span class="brand-name">宿舍报修</span>
      </div>
      <nav class="nav">
        <router-link to="/student" active-class="active">首页</router-link>
        <router-link to="/student/submit" active-class="active">一键报修</router-link>
        <router-link to="/student/knowledge" active-class="active">报修知识库</router-link>
        <router-link to="/student/profile" active-class="active">个人中心</router-link>
      </nav>
      <div class="right">
        <el-dropdown @command="onCommand">
          <span class="user-info">
            <el-avatar :size="30" style="background: #2f6bff">{{ user?.name?.charAt(0) }}</el-avatar>
            <span class="user-name">{{ user?.name }}</span>
            <el-icon><ArrowDown /></el-icon>
          </span>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item command="profile">个人中心</el-dropdown-item>
              <el-dropdown-item command="logout" divided>退出登录</el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </div>
    </header>
    <main class="content">
      <router-view />
    </main>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'

import { useUserStore } from '../stores/user'

const router = useRouter()
const userStore = useUserStore()
const user = userStore.user

function onCommand(cmd) {
  if (cmd === 'profile') {
    router.push('/student/profile')
  } else if (cmd === 'logout') {
    userStore.logout()
    ElMessage.success('已退出登录')
    router.push('/login')
  }
}
</script>

<style scoped>
.layout {
  min-height: 100%;
}

.topbar {
  height: 62px;
  background: rgba(255, 255, 255, 0.92);
  backdrop-filter: blur(10px);
  box-shadow: 0 1px 0 rgba(0, 0, 0, 0.05), 0 4px 16px rgba(30, 60, 140, 0.05);
  display: flex;
  align-items: center;
  padding: 0 32px;
  position: sticky;
  top: 0;
  z-index: 100;
}

.brand {
  display: flex;
  align-items: center;
  gap: 10px;
  cursor: pointer;
}

.brand-logo {
  width: 36px;
  height: 36px;
  border-radius: 10px;
  background: linear-gradient(135deg, #2f6bff, #5a85ff);
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 700;
  box-shadow: 0 4px 10px rgba(47, 107, 255, 0.35);
}

.brand-name {
  font-size: 17px;
  font-weight: 800;
  background: linear-gradient(90deg, #2f6bff, #5a85ff);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
}

.nav {
  display: flex;
  gap: 8px;
  margin-left: 48px;
  flex: 1;
}

.nav a {
  padding: 6px 14px;
  border-radius: 8px;
  color: #606266;
  text-decoration: none;
  font-size: 14px;
  transition: all 0.2s;
  white-space: nowrap;
}

.nav a:hover {
  color: #2f6bff;
  background: #eaf1ff;
}

.nav a.active {
  color: #2f6bff;
  background: #eaf1ff;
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
  max-width: 1100px;
  margin: 0 auto;
  padding: 24px 20px 40px;
}

@media (max-width: 768px) {
  .topbar {
    padding: 0 12px;
    gap: 8px;
  }

  .brand-name {
    display: none;
  }

  .nav {
    margin-left: 4px;
    gap: 2px;
    overflow-x: auto;
    scrollbar-width: none;
  }

  .nav::-webkit-scrollbar {
    display: none;
  }

  .nav a {
    padding: 6px 10px;
    font-size: 13px;
  }

  .user-name {
    display: none;
  }

  .content {
    padding: 16px 12px 28px;
  }
}
</style>
