<script setup lang="ts">
import { RouterView, RouterLink } from 'vue-router'
import { ToastHost } from '@/components/ui'
import { useCartStore } from '@/stores/cart'

const cart = useCartStore()
</script>

<template>
  <nav class="shop-nav">
    <RouterLink to="/shop" class="shop-brand">
      <span class="logo-icon">☕</span>
      <span class="brand-text">猫腻 MORNI COFFEE</span>
    </RouterLink>
    <div class="shop-nav-right">
      <RouterLink to="/login" class="nav-admin">管理入口</RouterLink>
      <RouterLink to="/shop" class="nav-cart">
        点单
        <span v-if="cart.count" class="cart-pill">{{ cart.count }}</span>
      </RouterLink>
    </div>
  </nav>

  <main class="shop-main">
    <RouterView v-slot="{ Component }">
      <component :is="Component" />
    </RouterView>
  </main>
  <ToastHost />
</template>

<style scoped>
.shop-nav {
  position: sticky;
  top: 0;
  z-index: 100;
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 60px;
  padding: 0 20px;
  background: linear-gradient(135deg, #2c1810 0%, #4a3228 55%, #6d4c3a 100%);
  box-shadow: 0 2px 16px rgba(44, 24, 16, 0.25);
}
.shop-brand {
  display: flex;
  align-items: center;
  gap: 10px;
  text-decoration: none;
}
.shop-brand .logo-icon {
  width: 34px; height: 34px;
  display: flex; align-items: center; justify-content: center;
  font-size: 19px;
  background: linear-gradient(135deg, #d4a373, #b8835a);
  border-radius: 50%;
}
.shop-brand .brand-text {
  color: #f5ede4;
  font-size: 17px;
  font-weight: 700;
  letter-spacing: 1px;
}
.shop-nav-right { display: flex; align-items: center; gap: 12px; }
.nav-cart {
  display: inline-flex; align-items: center; gap: 6px;
  color: #f5ede4; text-decoration: none; font-size: 14px;
  padding: 7px 16px; border-radius: 20px;
  background: rgba(255, 255, 255, 0.12);
  transition: 0.2s;
}
.nav-cart:hover { background: rgba(255, 255, 255, 0.2); }
.cart-pill {
  background: #c0392b; color: #fff; font-size: 11px; font-weight: 700;
  min-width: 18px; height: 18px; line-height: 18px; text-align: center;
  border-radius: 10px; padding: 0 5px;
}
.nav-admin {
  color: rgba(245, 237, 228, 0.45); text-decoration: none; font-size: 12px;
  transition: 0.2s;
}
.nav-admin:hover { color: rgba(245, 237, 228, 0.9); }

.shop-main { max-width: 960px; margin: 0 auto; padding: 22px 16px 120px; }

@media (max-width: 600px) {
  .shop-brand .brand-text { font-size: 15px; letter-spacing: 0; }
  .nav-cart { padding: 6px 12px; font-size: 13px; }
  .nav-admin { font-size: 11px; }
  .shop-main { padding: 16px 12px 130px; }
}
</style>
