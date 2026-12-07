<script setup lang="ts">
import { ref, watch } from 'vue'
import { RouterView, RouterLink, useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useToast } from '@/composables/useToast'
import { ToastHost } from '@/components/ui'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()
const toast = useToast()

const menuOpen = ref(false)

const links = [
  { to: '/dashboard', label: '📊 看板', match: '/dashboard' },
  { to: '/order/add', label: '🛒 点单', match: '/order/add' },
  { to: '/order', label: '🧾 订单', match: '/order' },
  { to: '/menu', label: '📋 菜单', match: '/menu' },
]

function isActive(match: string) {
  if (match === '/order') return route.path === '/order' || /^\/order\/\d+/.test(route.path)
  return route.path === match || route.path.startsWith(match)
}

function handleLogout() {
  auth.logout()
  toast.info('已退出登录')
  router.push('/login')
}

// 路由切换后自动收起移动端菜单
watch(() => route.fullPath, () => (menuOpen.value = false))
</script>

<template>
  <nav class="nav">
    <RouterLink to="/dashboard" class="nav-brand">
      <div class="logo-icon">☕</div>
      <div>
        <div class="logo-text">猫腻 MORNI</div>
        <div class="logo-sub">COFFEE</div>
      </div>
    </RouterLink>

    <button
      class="nav-toggle"
      :aria-expanded="menuOpen"
      aria-label="切换菜单"
      @click="menuOpen = !menuOpen"
    >
      {{ menuOpen ? '✕' : '☰' }}
    </button>

    <div class="nav-links" :class="{ open: menuOpen }">
      <RouterLink
        v-for="l in links"
        :key="l.to"
        :to="l.to"
        :class="{ active: isActive(l.match) }"
      >{{ l.label }}</RouterLink>
    </div>

    <div class="nav-user">
      <span class="nav-user-name">{{ auth.realName || auth.username }}</span>
      <button class="logout-btn" @click="handleLogout">退出</button>
    </div>
  </nav>

  <main class="main-box">
    <RouterView v-slot="{ Component }">
      <component :is="Component" />
    </RouterView>
  </main>
  <ToastHost />
</template>

<style scoped>
.nav-links a.active {
  color: #f5ede4;
  background: rgba(255, 255, 255, 0.14);
}
.nav-user {
  margin-left: auto;
  display: flex;
  align-items: center;
  gap: 12px;
  color: rgba(245, 237, 228, 0.8);
  font-size: 13px;
}
.logout-btn {
  background: rgba(255, 255, 255, 0.1);
  color: #f5ede4;
  border: 1px solid rgba(255, 255, 255, 0.2);
  padding: 5px 14px;
  border-radius: 8px;
  cursor: pointer;
  font-size: 13px;
  font-family: inherit;
  transition: 0.3s;
}
.logout-btn:hover { background: rgba(255, 255, 255, 0.2); }

/* ── 移动端：汉堡菜单 ── */
.nav-toggle {
  display: none;
  margin-left: auto;
  background: rgba(255, 255, 255, 0.1);
  color: #f5ede4;
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 8px;
  width: 40px;
  height: 40px;
  font-size: 20px;
  line-height: 1;
  cursor: pointer;
  font-family: inherit;
}
@media (max-width: 768px) {
  .nav-toggle { display: inline-flex; align-items: center; justify-content: center; }
  .nav-user { margin-left: 8px; }
  .nav-user-name { display: none; }
  .logout-btn { padding: 5px 10px; }
  .nav-links {
    position: absolute;
    top: 64px;
    left: 0;
    right: 0;
    flex-direction: column;
    gap: 2px;
    padding: 10px 16px 16px;
    background: linear-gradient(135deg, #3a2620 0%, #2c1810 100%);
    box-shadow: 0 12px 24px rgba(44, 24, 16, 0.25);
    transform: translateY(-8px);
    opacity: 0;
    pointer-events: none;
    transition: all 0.25s ease;
  }
  .nav-links.open {
    transform: translateY(0);
    opacity: 1;
    pointer-events: auto;
  }
  .nav-links a {
    padding: 12px 16px;
    font-size: 15px;
  }
}
</style>
