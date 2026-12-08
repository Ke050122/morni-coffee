<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { createCustomerOrder } from '@/api/order'
import { useCartStore } from '@/stores/cart'
import { useToast } from '@/composables/useToast'

const router = useRouter()
const toast = useToast()
const cart = useCartStore()

const memberName = ref('')
const note = ref('')
const submitting = ref(false)

const lines = computed(() =>
  cart.lines.map((l) => ({
    uid: l.uid,
    name: l.item.name,
    qty: l.qty,
    options: [l.sweetness, l.temp, l.addOn].filter(Boolean).join(' · '),
    subtotal: (l.unitPrice + (cart.addOnPrices?.[l.addOn] || 0)) * l.qty,
  })),
)

onMounted(() => {
  if (!cart.lines.length) router.replace('/shop')
})

function removeLine(uid: string) {
  cart.remove(uid)
  if (!cart.lines.length) router.replace('/shop')
}

async function submit() {
  if (!cart.lines.length) return
  submitting.value = true
  try {
    const result = await createCustomerOrder({
      member_name: memberName.value.trim(),
      payment: '到店支付',
      note: note.value,
      items: cart.lines.map((l) => ({
        item_id: l.item.id,
        qty: l.qty,
        sweetness: l.sweetness,
        temp: l.temp,
        add_on: l.addOn,
      })),
    })
    sessionStorage.setItem('morni_last_order', JSON.stringify(result))
    cart.clear()
    router.replace('/shop/success')
  } catch (e) {
    toast.error((e as Error).message)
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <div class="checkout">
    <h1 class="page-title">确认订单</h1>

    <section class="panel">
      <h2 class="panel-title">商品清单</h2>
      <div v-for="l in lines" :key="l.uid" class="line">
        <div class="line-main">
          <span class="line-name">{{ l.name }}</span>
          <span class="line-qty">× {{ l.qty }}</span>
        </div>
        <div v-if="l.options" class="line-options">{{ l.options }}</div>
        <div class="line-foot">
          <button type="button" class="line-del" @click="removeLine(l.uid)">移除</button>
          <span class="line-subtotal">¥{{ l.subtotal.toFixed(1) }}</span>
        </div>
      </div>
    </section>

    <section class="panel">
      <h2 class="panel-title">取餐信息（选填）</h2>
      <label class="field">
        <span>称呼</span>
        <input v-model="memberName" type="text" placeholder="例如：王先生 / 靠窗座位" maxlength="20" />
      </label>
      <label class="field">
        <span>备注</span>
        <input v-model="note" type="text" placeholder="例如：少冰、打包" maxlength="100" />
      </label>
    </section>

    <div class="summary">
      <div class="summary-row">
        <span>共 {{ cart.count }} 件</span>
        <span class="grand">合计 <strong>¥{{ cart.total.toFixed(1) }}</strong></span>
      </div>
      <p class="pay-hint">到店后选择微信 / 支付宝 / 现金支付</p>
    </div>

    <button type="button" class="submit" :disabled="submitting" @click="submit">
      {{ submitting ? '提交中...' : `提交订单 · ¥${cart.total.toFixed(1)}` }}
    </button>
  </div>
</template>

<style scoped>
.checkout { max-width: 560px; margin: 0 auto; }
.page-title { font-size: 20px; color: #3d2b1f; margin-bottom: 16px; }
.panel {
  background: #fff; border-radius: 16px; padding: 18px 18px;
  box-shadow: 0 2px 16px rgba(61, 43, 31, 0.06); margin-bottom: 14px;
}
.panel-title { font-size: 14px; font-weight: 700; color: #5c4033; margin-bottom: 12px; }
.line { padding: 10px 0; border-bottom: 1px solid #f0ebe4; }
.line:last-child { border-bottom: none; }
.line-main { display: flex; justify-content: space-between; align-items: baseline; }
.line-name { font-size: 14px; font-weight: 600; color: #3d2b1f; }
.line-qty { font-size: 13px; color: #8b7356; }
.line-options { font-size: 12px; color: #a89478; margin-top: 3px; }
.line-foot { display: flex; justify-content: space-between; align-items: center; margin-top: 6px; }
.line-del { background: none; border: none; color: #c0392b; font-size: 12px; cursor: pointer; font-family: inherit; }
.line-subtotal { font-size: 14px; font-weight: 700; color: #b8835a; }

.field { display: block; margin-bottom: 12px; }
.field span { display: block; font-size: 13px; color: #8b7356; margin-bottom: 6px; }
.field input {
  width: 100%; padding: 10px 12px; border: 1.5px solid #ddd0c0;
  border-radius: 10px; font-size: 14px; font-family: inherit; background: #fdfcfa; outline: none;
}
.field input:focus { border-color: #b8835a; box-shadow: 0 0 0 2px rgba(184, 131, 90, 0.12); }

.summary { margin: 18px 0; }
.summary-row { display: flex; justify-content: space-between; align-items: baseline; font-size: 14px; color: #5c4033; }
.grand strong { color: #c0392b; font-size: 22px; }
.pay-hint { font-size: 12px; color: #b0a090; margin-top: 6px; }

.submit {
  width: 100%; padding: 14px; border: none; border-radius: 12px;
  background: linear-gradient(135deg, #b8835a, #9a6b46); color: #fff;
  font-size: 16px; font-weight: 700; letter-spacing: 1px; font-family: inherit;
  cursor: pointer; box-shadow: 0 4px 14px rgba(184, 131, 90, 0.35); transition: 0.2s;
}
.submit:hover:not(:disabled) { filter: brightness(1.05); }
.submit:disabled { opacity: 0.7; cursor: not-allowed; }
</style>
