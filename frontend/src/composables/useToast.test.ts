import { describe, it, expect, vi, beforeEach } from 'vitest'
import { useToast } from '@/composables/useToast'

describe('useToast', () => {
  beforeEach(() => {
    vi.useFakeTimers()
    // 清空共享状态
    const { toasts } = useToast()
    toasts.splice(0, toasts.length)
  })

  it('success 推入一条 success 类型提示', () => {
    const { toasts, success } = useToast()
    success('保存成功')
    expect(toasts).toHaveLength(1)
    expect(toasts[0]).toMatchObject({ type: 'success', message: '保存成功' })
  })

  it('error / info 使用对应类型', () => {
    const { toasts, error, info } = useToast()
    error('出错了')
    info('提示')
    expect(toasts.map((t) => t.type)).toEqual(['error', 'info'])
  })

  it('到达 duration 后自动移除', () => {
    const { toasts, success } = useToast()
    success('短暂', )
    expect(toasts).toHaveLength(1)
    vi.advanceTimersByTime(3000)
    expect(toasts).toHaveLength(0)
  })
})
