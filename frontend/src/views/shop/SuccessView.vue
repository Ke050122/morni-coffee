<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import type { CustomerOrderResult } from '@/types'

const router = useRouter()
const order = ref<CustomerOrderResult | null>(null)

onMounted(() => {
  const raw = sessionStorage.getItem('morni_last_order')
  if (raw) {
    try { order.value = JSON.parse(raw) } catch { order.value = null }
  }
})

function backToShop() {
  sessionStorage.removeItem('morni_last_order')
  router.replace('/shop')
}
</script>

<template>
  <div class="success">
    <div v-if="order" class="card">
      <div class="tick">✓</div>
      <h1>下单成功</h1>
      <p class="sub">请凭订单号到前台取餐 / 结账</p>

      <div class="order-no">{{ order.order_no }}</div>

      <div class="detail">
        <div v-for="(it, i) in order.items" :key="i" class="detail-line">
          <span>{{ it.item_name }} × {{ it.quantity }}</span>
          <span>¥{{ it.subtotal.toFixed(1) }}</span>
        </div>
        <div class="detail-total">
          <span>合计</span>
          <strong>¥{{ order.final_price.toFixed(1) }}</strong>
        </div>
      </div>

      <div class="actions">
        <button type="button" class="btn-outline" @click="backToShop">继续点单</button>
      </div>
    </div>

    <div v-else class="card empty">
      <p>没有找到订单信息</p>
      <button type="button" class="btn-outline" @click="backToShop">返回点单</button>
    </div>
  </div>
</template>

<style scoped>
.success { max-width: 480px; margin: 20px auto; }
.card {
  background: #fff; border-radius: 20px; padding: 32px 24px; text-align: center;
  box-shadow: 0 8px 32px rgba(61, 43, 31, 0.1);
}
.tick {
  width: 68px; height: 68px; margin: 0 auto 16px;
  display: flex; align-items: center; justify-content: center;
  font-size: 36px; color: #fff; border-radius: 50%;
  background: linear-gradient(135deg, #7a9e7a, #5f805f);
  box-shadow: 0 6px 18px rgba(95, 128, 95, 0.4);
}
h1 { font-size: 22px; color: #3d2b1f; margin-bottom: 6px; }
.sub { font-size: 13px; color: #8b7356; margin-bottom: 20px; }
.order-no {
  display: inline-block; font-family: monospace; font-size: 15px; letter-spacing: 1px;
  color: #b8835a; background: #f8f1e8; padding: 8px 16px; border-radius: 10px;
  margin-bottom: 20px;
}
.detail { text-align: left; border-top: 1px dashed #e8ddd0; padding-top: 14px; }
.detail-line {
  display: flex; justify-content: space-between; font-size: 14px; color: #5c4033;
  padding: 6px 0;
}
.detail-total {
  display: flex; justify-content: space-between; align-items: baseline;
  margin-top: 10px; padding-top: 12px; border-top: 1.5px solid #f0ebe4;
  font-size: 15px; color: #3d2b1f;
}
.detail-total strong { color: #c0392b; font-size: 22px; }
.actions { margin-top: 24px; }
.btn-outline {
  padding: 11px 28px; border: 1.5px solid #b8835a; background: transparent;
  color: #9a6b46; border-radius: 10px; font-size: 14px; font-weight: 600;
  font-family: inherit; cursor: pointer; transition: 0.2s;
}
.btn-outline:hover { background: #f5ede4; }
.empty { padding: 40px 24px; color: #8b7356; }
.empty p { margin-bottom: 16px; }
</style>
