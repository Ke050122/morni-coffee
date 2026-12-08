<script setup lang="ts">
import { ref, onMounted, computed, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { getPublicMenu } from '@/api/menu'
import type { OrderableMenu, MenuItem } from '@/types'
import { useCartStore, parsePrice } from '@/stores/cart'
import { useToast } from '@/composables/useToast'
import { AppModal } from '@/components/ui'

const router = useRouter()
const toast = useToast()
const cart = useCartStore()

const menu = ref<OrderableMenu | null>(null)
const loading = ref(true)

const sweetnessLabels = computed(() => (menu.value?.sweetness ?? []).map((o) => o.label))
const tempLabels = computed(() => (menu.value?.temp ?? []).map((o) => o.label))
const addOnLabels = computed(() => (menu.value?.add_ons ?? []).map((o) => o.label))

onMounted(async () => {
  try {
    menu.value = await getPublicMenu()
    const priceMap: Record<string, number> = {}
    for (const o of menu.value.add_ons) priceMap[o.label] = o.price
    cart.setAddOnPrices(priceMap)
  } catch (e) {
    toast.error((e as Error).message)
  } finally {
    loading.value = false
  }
})

// ── 规格浮窗 ──
const modalOpen = ref(false)
const activeItem = ref<MenuItem | null>(null)
const opts = reactive({ sweetness: '', temp: '', addOn: '', qty: 1 })

const addOnPrice = computed(() => cart.addOnPrices?.[opts.addOn] || 0)
const unitPrice = computed(() => (activeItem.value ? parsePrice(activeItem.value.price) : 0))
const previewSubtotal = computed(() => (unitPrice.value + addOnPrice.value) * opts.qty)

function openItem(item: MenuItem) {
  activeItem.value = item
  opts.sweetness = ''
  opts.temp = ''
  opts.addOn = ''
  opts.qty = 1
  modalOpen.value = true
}

function stepQty(delta: number) {
  opts.qty = Math.max(1, opts.qty + delta)
}

function confirmAdd() {
  if (!activeItem.value) return
  cart.add(activeItem.value, {
    sweetness: opts.sweetness,
    temp: opts.temp,
    addOn: opts.addOn,
    qty: opts.qty,
  })
  modalOpen.value = false
  toast.success(`已加入：${activeItem.value.name}`)
}

function goCheckout() {
  if (!cart.lines.length) return
  router.push('/shop/checkout')
}
</script>

<template>
  <div class="shop-hero">
    <h1>🐱 猫腻咖啡 · 在线点单</h1>
    <p>选好口味，线上下单，到店取——每一杯都有猫腻</p>
  </div>

  <div v-if="loading" class="empty-state">菜单加载中...</div>

  <template v-else>
    <section v-for="g in menu?.groups" :key="g.category.id" class="cat">
      <h2 class="cat-title">
        <span class="icon">{{ g.category.icon }}</span>
        {{ g.category.name }}
        <span class="count">{{ g.items.length }}</span>
      </h2>
      <div class="grid">
        <button v-for="item in g.items" :key="item.id" type="button" class="card" @click="openItem(item)">
          <span class="name">{{ item.name }}</span>
          <span class="price">{{ item.price }}</span>
          <span v-if="item.is_featured" class="badge">★ 推荐</span>
        </button>
      </div>
    </section>

    <div v-if="!menu?.groups?.length" class="empty-state">暂无在售商品</div>
  </template>

  <!-- 底部购物车条 -->
  <Transition name="slide-up">
    <div v-if="cart.count" class="cart-bar">
      <div class="cart-info">
        <span class="cart-count">{{ cart.count }} 件</span>
        <span class="cart-total">¥{{ cart.total.toFixed(1) }}</span>
      </div>
      <button type="button" class="checkout-btn" @click="goCheckout">去结算</button>
    </div>
  </Transition>

  <!-- 规格浮窗 -->
  <AppModal v-model:open="modalOpen" :title="activeItem ? activeItem.name : '选择规格'" max-width="440px">
    <div v-if="activeItem" class="cfg">
      <div class="cfg-price">单价 <strong>¥{{ unitPrice }}</strong>（{{ activeItem.price }}）</div>

      <div v-if="sweetnessLabels.length" class="cfg-group">
        <div class="cfg-label">甜度</div>
        <div class="cfg-chips">
          <button v-for="s in sweetnessLabels" :key="s" type="button"
            class="chip" :class="{ on: opts.sweetness === s }" @click="opts.sweetness = s">{{ s }}</button>
        </div>
      </div>

      <div v-if="tempLabels.length" class="cfg-group">
        <div class="cfg-label">温度</div>
        <div class="cfg-chips">
          <button v-for="t in tempLabels" :key="t" type="button"
            class="chip" :class="{ on: opts.temp === t }" @click="opts.temp = t">{{ t }}</button>
        </div>
      </div>

      <div v-if="addOnLabels.length" class="cfg-group">
        <div class="cfg-label">加料</div>
        <div class="cfg-chips">
          <button type="button" class="chip" :class="{ on: opts.addOn === '' }" @click="opts.addOn = ''">不加</button>
          <button v-for="a in addOnLabels" :key="a" type="button"
            class="chip" :class="{ on: opts.addOn === a }" @click="opts.addOn = a">{{ a }}</button>
        </div>
      </div>

      <div class="cfg-group qty-row">
        <div class="cfg-label">数量</div>
        <div class="stepper">
          <button type="button" :disabled="opts.qty <= 1" @click="stepQty(-1)">−</button>
          <span>{{ opts.qty }}</span>
          <button type="button" @click="stepQty(1)">＋</button>
        </div>
      </div>
    </div>

    <template #footer>
      <button type="button" class="btn btn-success" @click="confirmAdd">
        加入购物车 · ¥{{ previewSubtotal.toFixed(1) }}
      </button>
    </template>
  </AppModal>
</template>

<style scoped>
.shop-hero { text-align: center; margin-bottom: 24px; }
.shop-hero h1 { font-size: 22px; color: #3d2b1f; margin-bottom: 6px; letter-spacing: 0.5px; }
.shop-hero p { font-size: 13px; color: #8b7356; }

.cat { margin-bottom: 22px; }
.cat-title {
  display: flex; align-items: center; gap: 8px;
  font-size: 16px; font-weight: 700; color: #5c4033;
  padding-bottom: 10px; margin-bottom: 12px;
  border-bottom: 1.5px solid #e8ddd0;
}
.cat-title .icon { font-size: 20px; }
.cat-title .count { font-size: 12px; color: #b0a090; font-weight: 400; }

.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); gap: 10px; }
.card {
  display: flex; flex-direction: column; align-items: center; gap: 4px;
  padding: 14px 10px; border-radius: 14px; border: 1.5px solid #e8ddd0;
  background: #fff; cursor: pointer; text-align: center; font-family: inherit;
  transition: all 0.2s;
}
.card:hover { border-color: #b8835a; transform: translateY(-2px); box-shadow: 0 6px 16px rgba(184, 131, 90, 0.16); }
.card .name { font-size: 13.5px; font-weight: 600; color: #3d2b1f; }
.card .price { font-size: 12.5px; color: #b8835a; font-weight: 500; }
.card .badge {
  font-size: 10px; background: #fdf6e3; color: #b8860b;
  padding: 1px 6px; border-radius: 8px;
}

/* 底部购物车条 */
.cart-bar {
  position: fixed; left: 50%; bottom: 18px; transform: translateX(-50%);
  width: min(600px, calc(100% - 24px));
  display: flex; align-items: center; justify-content: space-between; gap: 12px;
  padding: 12px 16px; border-radius: 16px;
  background: linear-gradient(135deg, #3d2b1f, #5c4033);
  box-shadow: 0 10px 30px rgba(44, 24, 16, 0.4);
  z-index: 200;
}
.cart-info { display: flex; align-items: baseline; gap: 12px; color: #f5ede4; }
.cart-count { font-size: 13px; opacity: 0.75; }
.cart-total { font-size: 20px; font-weight: 800; }
.checkout-btn {
  border: none; border-radius: 10px; padding: 10px 26px;
  background: linear-gradient(135deg, #d4a373, #b8835a); color: #fff;
  font-size: 15px; font-weight: 700; font-family: inherit; cursor: pointer;
  transition: 0.2s;
}
.checkout-btn:hover { filter: brightness(1.06); }

.slide-up-enter-active, .slide-up-leave-active { transition: all 0.25s ease; }
.slide-up-enter-from, .slide-up-leave-to { transform: translate(-50%, 120%); opacity: 0; }

.empty-state { text-align: center; padding: 40px 0; color: #c0b0a0; font-size: 14px; }

/* 浮窗配置（与后台一致） */
.cfg-price { font-size: 13px; color: #8b7356; margin-bottom: 14px; }
.cfg-price strong { color: #c0392b; font-size: 16px; }
.cfg-group { margin-bottom: 16px; }
.cfg-label { font-size: 13px; font-weight: 600; color: #5c4033; margin-bottom: 8px; }
.cfg-chips { display: flex; flex-wrap: wrap; gap: 8px; }
.chip {
  padding: 7px 14px; border-radius: 20px; border: 1.5px solid #e2d6c7;
  background: #fdfcfa; color: #6d4c3a; font-size: 13px; cursor: pointer;
  font-family: inherit; transition: all 0.18s;
}
.chip:hover { border-color: #b8835a; }
.chip.on { background: linear-gradient(135deg, #b8835a, #9a6b46); border-color: #b8835a; color: #fff; font-weight: 600; }
.qty-row { display: flex; align-items: center; justify-content: space-between; }
.qty-row .cfg-label { margin-bottom: 0; }
.stepper { display: flex; align-items: center; border: 1.5px solid #e2d6c7; border-radius: 10px; overflow: hidden; }
.stepper button { width: 38px; height: 36px; border: none; background: #fdfcfa; color: #5c4033; font-size: 18px; cursor: pointer; font-family: inherit; }
.stepper button:hover:not(:disabled) { background: #f5ede4; }
.stepper button:disabled { color: #d0c4b6; cursor: not-allowed; }
.stepper span { width: 44px; text-align: center; font-size: 15px; font-weight: 600; color: #3d2b1f; }

@media (max-width: 600px) {
  .grid { grid-template-columns: repeat(auto-fill, minmax(120px, 1fr)); gap: 8px; }
  .shop-hero h1 { font-size: 19px; }
}
</style>
