<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { getOrder } from '@/api/order'
import type { Order } from '@/types'
import { useToast } from '@/composables/useToast'

const route = useRoute()
const router = useRouter()
const toast = useToast()

const order = ref<Order | null>(null)
const loading = ref(true)

onMounted(async () => {
  try {
    order.value = await getOrder(Number(route.params.id))
  } catch (e) {
    toast.error((e as Error).message)
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <div class="header">
    <h1>🧾 订单详情 <span v-if="order">#{{ order.order_no }}</span></h1>
    <div style="display: flex; gap: 10px">
      <button class="btn btn-primary" @click="router.push('/order')">← 返回列表</button>
      <button class="btn btn-success" @click="router.push('/order/add')">➕ 新订单</button>
    </div>
  </div>

  <div v-if="loading" class="empty-state">加载中...</div>

  <div v-else-if="order" class="detail-grid">
    <!-- 订单信息 -->
    <div class="panel info-panel">
      <h3>📋 订单信息</h3>
      <table style="width: 100%; border-collapse: collapse">
        <tbody>
          <tr><td class="k">订单号</td><td><code>{{ order.order_no }}</code></td></tr>
          <tr><td class="k">顾客</td><td>{{ order.member_name }}</td></tr>
          <tr><td class="k">总价</td><td>¥{{ order.total_price.toFixed(1) }}</td></tr>
          <tr><td class="k">实付</td><td><strong style="color: #c0392b; font-size: 20px">¥{{ order.final_price.toFixed(1) }}</strong></td></tr>
          <tr><td class="k">支付</td><td>{{ order.payment }}</td></tr>
          <tr><td class="k">时间</td><td>{{ order.created_at }}</td></tr>
          <tr><td class="k">备注</td><td>{{ order.note || '-' }}</td></tr>
        </tbody>
      </table>
    </div>

    <!-- 商品明细 -->
    <div class="panel items-panel">
      <h3>🛒 商品明细</h3>
      <div class="table-wrap" style="box-shadow: none">
        <table>
          <thead>
            <tr>
              <th>品名</th><th style="width: 50px">数量</th><th style="width: 60px">单价</th>
              <th style="width: 80px">甜度</th><th style="width: 60px">温度</th><th style="width: 100px">加料</th><th style="width: 70px">小计</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="oi in order.items" :key="oi.id">
              <td style="font-weight: 600">{{ oi.item_name }}</td>
              <td style="text-align: center">{{ oi.quantity }}</td>
              <td style="text-align: center">¥{{ oi.unit_price.toFixed(1) }}</td>
              <td style="text-align: center; font-size: 12px; color: #8b7356">{{ oi.sweetness || '-' }}</td>
              <td style="text-align: center; font-size: 12px; color: #8b7356">{{ oi.temperature || '-' }}</td>
              <td style="text-align: center; font-size: 12px; color: #8b7356">{{ oi.add_ons || '-' }}</td>
              <td style="text-align: right; font-weight: 700">¥{{ oi.subtotal.toFixed(1) }}</td>
            </tr>
          </tbody>
          <tfoot>
            <tr>
              <td colspan="6" style="text-align: right; padding: 12px 8px; font-size: 16px; font-weight: 700; color: #5c4033">合计</td>
              <td style="text-align: right; padding: 12px 8px; font-size: 18px; font-weight: 700; color: #c0392b">¥{{ order.final_price.toFixed(1) }}</td>
            </tr>
          </tfoot>
        </table>
      </div>
    </div>
  </div>
</template>

<style scoped>
.detail-grid { display: flex; gap: 20px; flex-wrap: wrap; }
.info-panel { flex: 1; min-width: 280px; }
.items-panel { flex: 2; min-width: 400px; }
.panel {
  background: #fff;
  border-radius: 16px;
  padding: 24px;
  box-shadow: 0 2px 20px rgba(61, 43, 31, 0.06);
}
.panel h3 {
  color: #5c4033;
  margin-bottom: 16px;
  font-size: 17px;
}
.k {
  padding: 6px 0;
  color: #8b7356;
  width: 70px;
}
.empty-state { text-align: center; padding: 24px 0; color: #c0b0a0; font-size: 13px; }

@media (max-width: 768px) {
  .info-panel, .items-panel { flex: 1 1 100%; min-width: 0; }
  .detail-grid { gap: 14px; }
  .panel { padding: 18px 16px; border-radius: 14px; }
  .items-panel .table-wrap { overflow-x: auto; -webkit-overflow-scrolling: touch; }
  .items-panel table { min-width: 560px; }
}
</style>
