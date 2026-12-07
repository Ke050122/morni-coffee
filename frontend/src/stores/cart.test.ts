import { describe, it, expect, beforeEach } from 'vitest'
import { setActivePinia, createPinia } from 'pinia'
import { useCartStore, parsePrice } from '@/stores/cart'
import type { MenuItem } from '@/types'

function makeItem(over: Partial<MenuItem> = {}): MenuItem {
  return {
    id: 1,
    name: '枫伴青',
    category_id: 1,
    category: '鲜奶茶',
    category_icon: '🧋',
    price: 'M 15 / L 18',
    description: '',
    is_featured: false,
    is_available: true,
    ...over,
  }
}

describe('parsePrice', () => {
  it('取价格字符串最后一个数字', () => {
    expect(parsePrice('M 15 / L 18')).toBe(18)
  })
  it('处理全角括号', () => {
    expect(parsePrice('（350ml）12')).toBe(12)
  })
  it('空值回退 15', () => {
    expect(parsePrice('')).toBe(15)
    expect(parsePrice(undefined as unknown as string)).toBe(15)
  })
})

describe('useCartStore', () => {
  beforeEach(() => setActivePinia(createPinia()))

  it('add 累加行并计算数量', () => {
    const cart = useCartStore()
    cart.add(makeItem({ id: 1 }))
    cart.add(makeItem({ id: 2, price: '20' }))
    expect(cart.lines).toHaveLength(2)
    expect(cart.count).toBe(2)
  })

  it('total 按单价+加料 × 数量计算', () => {
    const cart = useCartStore()
    cart.setAddOnPrices({ 椰果: 2 })
    cart.add(makeItem({ price: '10' }))
    const uid = cart.lines[0].uid
    cart.update(uid, { qty: 3, addOn: '椰果' })
    // (10 + 2) * 3 = 36
    expect(cart.total).toBe(36)
  })

  it('remove 删除指定行', () => {
    const cart = useCartStore()
    cart.add(makeItem())
    const uid = cart.lines[0].uid
    cart.remove(uid)
    expect(cart.lines).toHaveLength(0)
    expect(cart.count).toBe(0)
  })

  it('clear 清空购物车', () => {
    const cart = useCartStore()
    cart.add(makeItem())
    cart.add(makeItem({ id: 9 }))
    cart.clear()
    expect(cart.lines).toHaveLength(0)
    expect(cart.total).toBe(0)
  })
})
