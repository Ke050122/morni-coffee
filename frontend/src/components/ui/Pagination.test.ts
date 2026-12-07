import { describe, it, expect } from 'vitest'
import { mount } from '@vue/test-utils'
import { Pagination } from '@/components/ui'

describe('Pagination', () => {
  it('正确计算总页数', () => {
    const w = mount(Pagination, { props: { page: 1, total: 25, size: 10 } })
    expect(w.text()).toContain('第 1 页 / 共 3 页')
  })

  it('第一页时上一页禁用不可发出事件', async () => {
    const w = mount(Pagination, { props: { page: 1, total: 30, size: 10 } })
    const prev = w.findAll('a')[0]
    expect(prev.classes()).toContain('disabled')
    await prev.trigger('click')
    expect(w.emitted('change')).toBeUndefined()
  })

  it('点击下一页发出 change 事件', async () => {
    const w = mount(Pagination, { props: { page: 1, total: 30, size: 10 } })
    const next = w.findAll('a')[1]
    await next.trigger('click')
    expect(w.emitted('change')?.[0]).toEqual([2])
  })

  it('末页时下一页禁用', () => {
    const w = mount(Pagination, { props: { page: 3, total: 30, size: 10 } })
    const next = w.findAll('a')[1]
    expect(next.classes()).toContain('disabled')
  })
})
