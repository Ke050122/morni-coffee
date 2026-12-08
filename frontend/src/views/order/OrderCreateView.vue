<script setup lang="ts">
import { ref, onMounted, computed, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { getOrderableMenu } from '@/api/menu'
import { createOrder } from '@/api/order'
import type { OrderableMenu, MenuItem } from '@/types'
import { useCartStore, parsePrice } from '@/stores/cart'
import { useToast } from '@/composables/useToast'
import { useForm, type FormSchema } from '@/composables/useForm'
import { AppModal } from '@/components/ui'

const router = useRouter()
const toast = useToast()
const cart = useCartStore()

const menu = ref<OrderableMenu | null>(null)
const loading = ref(true)
const submitting = ref(false)

const meta = reactive({ member_name: '', payment: '微信', note: '' })
const schema: FormSchema<typeof meta> = {
  member_name: {
    validators: [
      (v) =>
        typeof v === 'string' && v.trim().length > 20 ? '顾客名不超过 20 字' : undefined,
    ],
  },
}
const { errors, validate, validateField } = useForm(meta, schema)

const sweetnessLabels = computed(() => (menu.value?.sweetness ?? []).map((o) => o.label))
const tempLabels = computed(() => (menu.value?.temp ?? []).map((o) => o.label))
const addOnLabels = computed(() => (menu.value?.add_ons ?? []).map((o) => o.label))

onMounted(async () => {
  try {
    menu.value = await getOrderableMenu()
    const priceMap: Record<string, number> = {}
    for (const o of menu.value.add_ons) priceMap[o.label] = o.price
    cart.setAddOnPrices(priceMap)
  } catch (e) {
    toast.error((e as Error).message)
  } finally {
    loading.value = false
  }
})

// ── 商品配置浮窗 ──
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
  toast.success(`已加入购物车：${activeItem.value.name}`)
}

function lineSubtotal(uid: string) {
  const l = cart.lines.find((x) => x.uid === uid)
  if (!l) return 0
  return (l.unitPrice + (cart.addOnPrices?.[l.addOn] || 0)) * l.qty
}

function setSweet(uid: string, v: string) { cart.update(uid, { sweetness: v }) }
function setTemp(uid: string, v: string) { cart.update(uid, { temp: v }) }
function setAddOn(uid: string, v: string) { cart.update(uid, { addOn: v }) }
function setQty(uid: string, v: string) {
  const n = parseInt(v, 10)
  cart.update(uid, { qty: !isNaN(n) && n > 0 ? n : 1 })
}

function clear() {
  if (!cart.lines.length) return
  if (confirm('确定清空购物车？')) cart.clear()
}

async function submit() {
  if (!cart.lines.length) { toast.error('请至少添加一个商品'); return }
  if (!validate()) { toast.error(Object.values(errors)[0] as string); return }
  submitting.value = true
  try {
    const order = await createOrder({
      member_name: meta.member_name.trim(),
      payment: meta.payment,
      note: meta.note,
      items: cart.lines.map((l) => ({
        item_id: l.item.id,
        qty: l.qty,
        sweetness: l.sweetness,
        temp: l.temp,
        add_on: l.addOn,
      })),
    })
    cart.clear()
    toast.success('下单成功')
    router.push(`/order/${order.id}`)
  } catch (e) {
    toast.error((e as Error).message)
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <div class="header">
    <h1>🛒 快速点单 <span>猫腻 MORNI COFFEE</span></h1>
  </div>

  <div v-if="loading" class="empty-state">加载中...</div>

  <div v-else class="order-layout">
    <!-- 左侧：商品选择 -->
    <div class="order-left">
      <div v-for="g in menu?.groups" :key="g.category.id" class="cat-section">
        <div class="cat-title">
          <span class="icon">{{ g.category.icon }}</span>
          {{ g.category.name }}
          <span class="cat-count">{{ g.items.length }}</span>
        </div>
        <div class="menu-grid">
          <div v-for="item in g.items" :key="item.id" class="menu-card" @click="openItem(item)">
            <div class="name">{{ item.name }}</div>
            <div class="price">{{ item.price }}</div>
            <div v-if="item.is_featured" class="badge-feat">★ 推荐</div>
          </div>
        </div>
      </div>
    </div>

    <!-- 右侧：购物车 -->
    <div class="order-right">
      <div class="cart-panel">
        <h3>🛒 购物车 <span v-if="cart.count" class="badge-qty">{{ cart.count }}</span></h3>
        <div v-if="!cart.lines.length" class="cart-empty">点击左侧商品添加</div>

        <template v-else>
          <div class="cart-items">
            <div v-for="l in cart.lines" :key="l.uid" class="cart-item">
              <div class="row1">
                <span class="name">{{ l.item.name }}</span>
                <span class="subtotal">¥{{ lineSubtotal(l.uid).toFixed(1) }}</span>
              </div>
              <div class="row2">
                <select :value="l.sweetness" @change="setSweet(l.uid, ($event.target as HTMLSelectElement).value)">
                  <option value="">甜度</option>
                  <option v-for="s in sweetnessLabels" :key="s" :value="s">{{ s }}</option>
                </select>
                <select :value="l.temp" @change="setTemp(l.uid, ($event.target as HTMLSelectElement).value)">
                  <option value="">温度</option>
                  <option v-for="t in tempLabels" :key="t" :value="t">{{ t }}</option>
                </select>
                <select :value="l.addOn" @change="setAddOn(l.uid, ($event.target as HTMLSelectElement).value)">
                  <option value="">加料</option>
                  <option v-for="a in addOnLabels" :key="a" :value="a">{{ a }}</option>
                </select>
                <input
                  class="qty"
                  type="number"
                  min="1"
                  :value="l.qty"
                  @change="setQty(l.uid, ($event.target as HTMLInputElement).value)"
                />
                <button class="del-btn" type="button" @click="cart.remove(l.uid)">✕</button>
              </div>
            </div>
          </div>

          <div class="cart-footer">
            <div class="cart-total">
              <span>合计</span>
              <span class="amount">¥{{ cart.total.toFixed(1) }}</span>
            </div>
            <div class="cart-info">
              <input
                v-model="meta.member_name"
                type="text"
                placeholder="顾客名（默认散客）"
                :class="{ invalid: errors.member_name }"
                @input="validateField('member_name')"
              />
              <div v-if="errors.member_name" class="field-error">{{ errors.member_name }}</div>
              <select v-model="meta.payment">
                <option value="微信">微信</option>
                <option value="支付宝">支付宝</option>
                <option value="现金">现金</option>
              </select>
              <input v-model="meta.note" type="text" placeholder="备注（选填）" />
            </div>
            <div class="cart-actions">
              <button type="button" class="btn btn-danger" @click="clear">清空</button>
              <button type="button" class="btn btn-success" :disabled="submitting" @click="submit">
                {{ submitting ? '提交中...' : '提交订单' }}
              </button>
            </div>
          </div>
        </template>
      </div>
    </div>
  </div>

  <!-- 商品配置浮窗 -->
  <AppModal v-model:open="modalOpen" :title="activeItem ? activeItem.name : '选择规格'" max-width="440px">
    <div v-if="activeItem" class="cfg">
      <div class="cfg-price">单价 <strong>¥{{ unitPrice }}</strong>（{{ activeItem.price }}）</div>

      <div v-if="sweetnessLabels.length" class="cfg-group">
        <div class="cfg-label">甜度</div>
        <div class="cfg-chips">
          <button
            v-for="s in sweetnessLabels" :key="s" type="button"
            class="chip" :class="{ on: opts.sweetness === s }"
            @click="opts.sweetness = s"
          >{{ s }}</button>
        </div>
      </div>

      <div v-if="tempLabels.length" class="cfg-group">
        <div class="cfg-label">温度</div>
        <div class="cfg-chips">
          <button
            v-for="t in tempLabels" :key="t" type="button"
            class="chip" :class="{ on: opts.temp === t }"
            @click="opts.temp = t"
          >{{ t }}</button>
        </div>
      </div>

      <div v-if="addOnLabels.length" class="cfg-group">
        <div class="cfg-label">加料</div>
        <div class="cfg-chips">
          <button type="button" class="chip" :class="{ on: opts.addOn === '' }" @click="opts.addOn = ''">不加</button>
          <button
            v-for="a in addOnLabels" :key="a" type="button"
            class="chip" :class="{ on: opts.addOn === a }"
            @click="opts.addOn = a"
          >{{ a }}</button>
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
.order-layout { display: flex; gap: 24px; align-items: flex-start; }
.order-left { flex: 1; min-width: 0; }
.order-right { width: 380px; flex-shrink: 0; }
.cat-section { margin-bottom: 20px; }
.cat-title {
  font-size: 15px; font-weight: 700; color: #5c4033;
  padding: 8px 0 10px; border-bottom: 1.5px solid #e8ddd0; margin-bottom: 10px;
  display: flex; align-items: center; gap: 8px;
}
.cat-title .icon { font-size: 20px; }
.cat-count { font-size: 12px; color: #b0a090; font-weight: 400; }
.menu-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); gap: 8px; }
.menu-card {
  padding: 12px 10px; border-radius: 12px; border: 1.5px solid #e8ddd0;
  cursor: pointer; transition: all 0.25s; background: #fdfcfa; text-align: center;
}
.menu-card:hover {
  border-color: #b8835a; background: #f5ede4; transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(184, 131, 90, 0.15);
}
.menu-card .name { font-size: 13px; font-weight: 600; color: #3d2b1f; margin-bottom: 4px; }
.menu-card .price { font-size: 12px; color: #b8835a; font-weight: 500; }
.menu-card .badge-feat {
  display: inline-block; font-size: 10px; background: #fdf6e3; color: #b8860b;
  padding: 1px 6px; border-radius: 8px; margin-top: 4px;
}
.cart-panel {
  background: #fff; border-radius: 16px; box-shadow: 0 2px 24px rgba(61, 43, 31, 0.08);
  padding: 20px; position: sticky; top: 88px;
}
.cart-panel h3 {
  font-size: 17px; font-weight: 700; color: #3d2b1f;
  padding-bottom: 14px; border-bottom: 2px solid #f0ebe4;
  margin-bottom: 14px; display: flex; align-items: center; gap: 8px;
}
.cart-empty { text-align: center; padding: 40px 0; color: #c0b0a0; font-size: 14px; }
.cart-items { max-height: 420px; overflow-y: auto; }
.cart-item { padding: 12px 0; border-bottom: 1px solid #f0ebe4; }
.cart-item:last-child { border-bottom: none; }
.cart-item .row1 { display: flex; justify-content: space-between; align-items: center; }
.cart-item .row1 .name { font-weight: 600; font-size: 14px; color: #3d2b1f; }
.cart-item .row1 .subtotal { color: #b8835a; font-weight: 700; font-size: 14px; }
.cart-item .row2 { display: flex; gap: 6px; flex-wrap: wrap; margin-top: 8px; }
.cart-item .row2 select, .cart-item .row2 input {
  font-size: 11px; padding: 4px 6px; border: 1px solid #ddd0c0;
  border-radius: 6px; background: #fdfcfa; outline: none; font-family: inherit;
}
.cart-item .row2 .qty { width: 46px; text-align: center; }
.del-btn {
  background: none; border: none; color: #c0392b; cursor: pointer;
  font-size: 16px; padding: 0 2px; line-height: 1;
}
.cart-footer { border-top: 2px solid #f0ebe4; padding-top: 14px; margin-top: 6px; }
.cart-total { display: flex; justify-content: space-between; font-size: 20px; font-weight: 700; color: #3d2b1f; margin-bottom: 6px; }
.cart-total .amount { color: #c0392b; }
.cart-info input, .cart-info select {
  width: 100%; padding: 8px 12px; margin-top: 8px; border: 1.5px solid #ddd0c0;
  border-radius: 8px; font-size: 13px; font-family: inherit; background: #fdfcfa; outline: none;
}
.cart-info input:focus, .cart-info select:focus {
  border-color: #b8835a; box-shadow: 0 0 0 2px rgba(184, 131, 90, 0.12);
}
.cart-info input.invalid { border-color: #c0392b; box-shadow: 0 0 0 2px rgba(192, 57, 43, 0.12); }
.cart-actions { display: flex; gap: 10px; margin-top: 14px; }
.cart-actions .btn { flex: 1; justify-content: center; }
.badge-qty {
  display: inline-block; background: #c0392b; color: #fff; font-size: 10px;
  font-weight: 700; padding: 1px 7px; border-radius: 10px;
}
.empty-state { text-align: center; padding: 24px 0; color: #c0b0a0; font-size: 13px; }

/* 浮窗内配置样式 */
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
.chip.on {
  background: linear-gradient(135deg, #b8835a, #9a6b46);
  border-color: #b8835a; color: #fff; font-weight: 600;
}
.qty-row { display: flex; align-items: center; justify-content: space-between; }
.qty-row .cfg-label { margin-bottom: 0; }
.stepper { display: flex; align-items: center; border: 1.5px solid #e2d6c7; border-radius: 10px; overflow: hidden; }
.stepper button {
  width: 38px; height: 36px; border: none; background: #fdfcfa; color: #5c4033;
  font-size: 18px; cursor: pointer; font-family: inherit; transition: 0.18s;
}
.stepper button:hover:not(:disabled) { background: #f5ede4; }
.stepper button:disabled { color: #d0c4b6; cursor: not-allowed; }
.stepper span { width: 44px; text-align: center; font-size: 15px; font-weight: 600; color: #3d2b1f; }

@media (max-width: 820px) {
  .order-layout { flex-direction: column; align-items: stretch; }
  .order-right { width: 100%; }
  .cart-panel { position: static; }
  .menu-grid { grid-template-columns: repeat(auto-fill, minmax(120px, 1fr)); }
}
</style>
