import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import type { MenuItem } from '@/types'

export interface CartLine {
  uid: string
  item: MenuItem
  unitPrice: number
  qty: number
  sweetness: string
  temp: string
  addOn: string
}

/** 从价格字符串提取最后一个数字，如 "M 15 / L 18" -> 18 */
export function parsePrice(price: string): number {
  const parts = String(price ?? '').replace(/[（）]/g, ' ').split(/\s+/)
  for (let i = parts.length - 1; i >= 0; i--) {
    const n = parseFloat(parts[i])
    if (!isNaN(n)) return n
  }
  return 15
}

export const useCartStore = defineStore('cart', () => {
  const lines = ref<CartLine[]>([])
  const addOnPrices = ref<Record<string, number>>({})
  let seq = 0

  const count = computed(() => lines.value.reduce((s, l) => s + l.qty, 0))
  const total = computed(() =>
    lines.value.reduce((s, l) => s + (l.unitPrice + (addOnPrices.value[l.addOn] || 0)) * l.qty, 0),
  )

  function add(item: MenuItem) {
    lines.value.push({
      uid: `c${seq++}`,
      item,
      unitPrice: parsePrice(item.price),
      qty: 1,
      sweetness: '',
      temp: '',
      addOn: '',
    })
  }

  function remove(uid: string) {
    lines.value = lines.value.filter((l) => l.uid !== uid)
  }

  function update(uid: string, patch: Partial<CartLine>) {
    const line = lines.value.find((l) => l.uid === uid)
    if (line) Object.assign(line, patch)
  }

  function clear() {
    lines.value = []
  }

  function setAddOnPrices(map: Record<string, number>) {
    addOnPrices.value = map
  }

  return { lines, count, total, add, remove, update, clear, setAddOnPrices, addOnPrices }
})
