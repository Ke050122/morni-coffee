import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    // ── 顾客端（公开，无需登录）──
    {
      path: '/shop',
      component: () => import('@/layouts/ShopLayout.vue'),
      children: [
        { path: '', name: 'shop', component: () => import('@/views/shop/ShopView.vue'), meta: { public: true, title: '在线点单' } },
        { path: 'checkout', name: 'shop-checkout', component: () => import('@/views/shop/CheckoutView.vue'), meta: { public: true, title: '确认订单' } },
        { path: 'success', name: 'shop-success', component: () => import('@/views/shop/SuccessView.vue'), meta: { public: true, title: '下单成功' } },
      ],
    },
    {
      path: '/login',
      name: 'login',
      component: () => import('@/views/LoginView.vue'),
      meta: { public: true, title: '登录' },
    },
    // ── 管理端（需登录）；根路径默认进顾客点单端 ──
    {
      path: '/',
      component: () => import('@/layouts/MainLayout.vue'),
      redirect: '/shop',
      children: [
        { path: 'dashboard', name: 'dashboard', component: () => import('@/views/DashboardView.vue'), meta: { title: '数据看板' } },
        { path: 'menu', name: 'menu', component: () => import('@/views/menu/MenuListView.vue'), meta: { title: '菜单管理' } },
        { path: 'menu/add', name: 'menu-add', component: () => import('@/views/menu/MenuFormView.vue'), meta: { title: '新增菜单' } },
        { path: 'menu/edit/:id', name: 'menu-edit', component: () => import('@/views/menu/MenuFormView.vue'), meta: { title: '编辑菜单' } },
        { path: 'order', name: 'order', component: () => import('@/views/order/OrderListView.vue'), meta: { title: '订单管理' } },
        { path: 'order/add', name: 'order-add', component: () => import('@/views/order/OrderCreateView.vue'), meta: { title: '点单' } },
        { path: 'order/:id', name: 'order-detail', component: () => import('@/views/order/OrderDetailView.vue'), meta: { title: '订单详情' } },
      ],
    },
    { path: '/:pathMatch(.*)*', redirect: '/shop' },
  ],
})

router.beforeEach((to) => {
  const auth = useAuthStore()
  if (!to.meta.public && !auth.isLoggedIn) {
    return { name: 'login', query: { redirect: to.fullPath } }
  }
  if (to.name === 'login' && auth.isLoggedIn) {
    return { name: 'dashboard' }
  }
  return true
})

router.afterEach((to) => {
  document.title = to.meta.title ? `${to.meta.title} · 猫腻 MORNI COFFEE` : '猫腻 MORNI COFFEE'
})

export default router
