import { createRouter, createWebHistory, type RouteRecordRaw } from 'vue-router'
import { useUserStore } from '@/stores/user'

// 路由表就写在这儿了
// 带 public: true 的是不需要登录就能进的，比如登录页和填报页
// 这俩得跟后端白名单对上，不然跳转过来还是被拦
const luYouLieBiao: RouteRecordRaw[] = [
  { path: '/login', name: 'login', component: () => import('@/views/Login.vue'), meta: { public: true } },
  {
    path: '/',
    component: () => import('@/views/Layout.vue'),
    redirect: '/forms',
    children: [
      { path: 'forms', name: 'forms', component: () => import('@/views/FormList.vue'), meta: { title: '我的表单', permission: 'form:template:view' } },
      { path: 'forms/:id/designer', name: 'designer', component: () => import('@/views/Designer.vue'), meta: { title: '表单设计', permission: 'form:edit' } },
      { path: 'forms/:id/data', name: 'data', component: () => import('@/views/DataList.vue'), meta: { title: '填报数据', permission: 'form:data:view' } },
      { path: 'forms/:id/stats', name: 'stats', component: () => import('@/views/Stats.vue'), meta: { title: '回收统计', permission: 'form:data:view' } },
      { path: 'forms/:id/ai', name: 'ai', component: () => import('@/views/AiReview.vue'), meta: { title: '智能复核', permission: 'form:ai:review' } }
    ]
  },
  { path: '/fill/:code', name: 'fill', component: () => import('@/views/Fill.vue'), meta: { public: true } },
  { path: '/s/:token', name: 'share', component: () => import('@/views/Fill.vue'), meta: { public: true } }
]

export const router = createRouter({ history: createWebHistory(), routes: luYouLieBiao })

// 每次跳转之前都过一遍这个守卫
// 干两件事：没登录的踢去登录页，没权限的踢回表单列表
router.beforeEach(async (muBiao) => {
  const dangQianYongHu = useUserStore()

  // 第一关：没令牌又不让匿名访问，直接去登录
  // 顺便把原来想去的地方记下来，登录完还能回去
  if (!dangQianYongHu.token && !muBiao.meta.public && muBiao.name !== 'login') {
    return { name: 'login', query: { redirect: muBiao.fullPath } }
  }

  // 有令牌但还没拉用户信息，就先拉一下
  if (dangQianYongHu.token && !dangQianYongHu.user) {
    await dangQianYongHu.loadMe()
  }

  // 第二关：这个页面要权限的话，再看看用户有没有
  if (muBiao.meta.permission && !dangQianYongHu.hasPermission(muBiao.meta.permission as string)) {
    return { name: 'forms' }
  }

  return true
})
