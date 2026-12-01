import { createRouter, createWebHistory } from 'vue-router'

import { getToken, getUser } from '../utils/storage'

const routes = [
  { path: '/login', name: 'Login', component: () => import('../views/Login.vue'), meta: { title: '登录' } },
  { path: '/register', name: 'Register', component: () => import('../views/Register.vue'), meta: { title: '注册' } },
  {
    path: '/student',
    component: () => import('../layouts/StudentLayout.vue'),
    meta: { roles: ['student'] },
    children: [
      { path: '', name: 'StudentHome', component: () => import('../views/student/HomeView.vue'), meta: { title: '首页' } },
      { path: 'submit', name: 'SubmitRepair', component: () => import('../views/student/SubmitRepair.vue'), meta: { title: '一键报修' } },
      { path: 'orders/:id', name: 'StudentOrderDetail', component: () => import('../views/student/OrderDetail.vue'), meta: { title: '工单详情' } },
      { path: 'knowledge', name: 'StudentKnowledge', component: () => import('../views/student/Knowledge.vue'), meta: { title: '报修知识库' } },
      { path: 'profile', name: 'StudentProfile', component: () => import('../views/student/StudentProfile.vue'), meta: { title: '个人中心' } }
    ]
  },
  {
    path: '/worker',
    component: () => import('../layouts/WorkerLayout.vue'),
    meta: { roles: ['worker'] },
    children: [
      { path: '', name: 'WorkerDashboard', component: () => import('../views/worker/WorkerDashboard.vue'), meta: { title: '维修工作台' } },
      { path: 'orders/:id', name: 'WorkerOrderDetail', component: () => import('../views/worker/HandleOrder.vue'), meta: { title: '工单处理' } },
      { path: 'schedule', name: 'WorkerSchedule', component: () => import('../views/worker/Schedule.vue'), meta: { title: '日程日历' } },
      { path: 'profile', name: 'WorkerProfile', component: () => import('../views/worker/WorkerProfile.vue'), meta: { title: '个人中心' } }
    ]
  },
  {
    path: '/admin',
    component: () => import('../layouts/AdminLayout.vue'),
    meta: { roles: ['admin'] },
    children: [
      { path: '', name: 'AdminHome', component: () => import('../views/admin/AdminHome.vue'), meta: { title: '数据概览' } },
      { path: 'orders/:id', name: 'AdminOrderDetail', component: () => import('../views/admin/AdminOrderDetail.vue'), meta: { title: '工单详情' } },
      { path: 'users', name: 'UserManage', component: () => import('../views/admin/UserManage.vue'), meta: { title: '用户管理' } },
      { path: 'dispatch', name: 'OrderDispatch', component: () => import('../views/admin/OrderDispatch.vue'), meta: { title: '工单调度' } },
      { path: 'workers', name: 'WorkerManage', component: () => import('../views/admin/WorkerManage.vue'), meta: { title: '维修人员管理' } },
      { path: 'announcements', name: 'AnnouncementManage', component: () => import('../views/admin/AnnouncementManage.vue'), meta: { title: '公告管理' } },
      { path: 'knowledge', name: 'KnowledgeManage', component: () => import('../views/admin/KnowledgeManage.vue'), meta: { title: '知识库管理' } },
      { path: 'statistics', name: 'StatisticsBoard', component: () => import('../views/admin/StatisticsBoard.vue'), meta: { title: '数据统计' } }
    ]
  },
  { path: '/:pathMatch(.*)*', redirect: '/login' }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  const token = getToken()
  const user = getUser()
  document.title = (to.meta.title ? to.meta.title + ' - ' : '') + '宿舍报修与进度追踪系统'

  if (!token) {
    if (to.path === '/login' || to.path === '/register') {
      next()
    } else {
      next('/login')
    }
    return
  }
  if (to.path === '/login' || to.path === '/register') {
    const home = user && user.role === 'admin' ? '/admin' : user && user.role === 'worker' ? '/worker' : '/student'
    next(home)
    return
  }
  const roles = to.matched.find((r) => r.meta && r.meta.roles)
  if (roles && user && !roles.meta.roles.includes(user.role)) {
    const home = user.role === 'admin' ? '/admin' : user.role === 'worker' ? '/worker' : '/student'
    next(home)
    return
  }
  next()
})

export default router
