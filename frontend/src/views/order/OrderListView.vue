<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { getOrders, deleteOrder } from '@/api/order'
import type { Order } from '@/types'
import { useToast } from '@/composables/useToast'
import { Pagination } from '@/components/ui'

const router = useRouter()
const toast = useToast()

const orders = ref<Order[]>([])
const total = ref(0)
const page = ref(1)
const size = ref(15)
const keyword = ref('')
const loading = ref(false)

async function load() {
  loading.value = true
  try {
    const res = await getOrders({ page: page.value, size: size.value, keyword: keyword.value.trim() || undefined })
    orders.value = res.orders ?? []
    total.value = res.total
  } catch (e) {
    toast.error((e as Error).message)
  } finally {
    loading.value = false
  }
}

function search() {
  page.value = 1
  load()
}

function changePage(p: number) {
  page.value = p
  load()
}

async function remove(o: Order) {
  if (!confirm(`确定删除订单 ${o.order_no}？`)) return
  try {
    await deleteOrder(o.id)
    toast.success('已删除')
    if (orders.value.length === 1 && page.value > 1) page.value--
    load()
  } catch (e) {
    toast.error((e as Error).message)
  }
}

onMounted(load)
</script>

<template>
  <div class="header">
    <h1>🧾 订单管理 <span>猫腻 MORNI COFFEE</span></h1>
    <button class="btn btn-success" @click="router.push('/order/add')">➕ 新建订单</button>
  </div>

  <div class="toolbar">
    <div class="search-area">
      <form style="display: flex; gap: 10px" @submit.prevent="search">
        <input v-model="keyword" type="text" placeholder="搜索订单号..." />
        <button type="submit" class="btn btn-primary">🔍 搜索</button>
      </form>
    </div>
  </div>

  <div class="stats">🧾 共 {{ total }} 笔订单</div>

  <div class="table-wrap">
    <table>
      <thead>
        <tr>
          <th>ID</th><th>订单号</th><th>顾客</th><th>来源</th><th>总价</th><th>实付</th><th>支付</th><th>时间</th><th>操作</th>
        </tr>
      </thead>
      <tbody>
        <tr v-if="loading"><td colspan="9" style="text-align: center; color: #b0a090">加载中...</td></tr>
        <tr v-else-if="!orders.length"><td colspan="9" style="text-align: center; color: #b0a090">暂无订单</td></tr>
        <template v-else>
          <tr v-for="o in orders" :key="o.id">
            <td>{{ o.id }}</td>
            <td><code style="font-size: 13px">{{ o.order_no }}</code></td>
            <td>{{ o.member_name }}</td>
            <td>
              <span :class="['badge', o.source === 'customer' ? 'badge-success' : 'badge-info']">
                {{ o.source === 'customer' ? '顾客' : '店员' }}
              </span>
            </td>
            <td>¥{{ o.total_price.toFixed(1) }}</td>
            <td><strong>¥{{ o.final_price.toFixed(1) }}</strong></td>
            <td><span class="badge badge-info">{{ o.payment }}</span></td>
            <td style="font-size: 13px; color: #999">{{ o.created_at }}</td>
            <td>
              <button class="btn btn-primary btn-sm" @click="router.push(`/order/${o.id}`)">详情</button>
              <button class="btn btn-danger btn-sm" style="margin-left: 6px" @click="remove(o)">删除</button>
            </td>
          </tr>
        </template>
      </tbody>
    </table>
  </div>

  <Pagination :page="page" :total="total" :size="size" @change="changePage" />
</template>
