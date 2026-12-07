import { onBeforeUnmount, onMounted, shallowRef, watch, type Ref } from 'vue'
import { echarts, type EChartsInstance, type EChartsOption } from '@/lib/echarts'

/**
 * 把 ECharts 实例的生命周期挂到某个容器 ref 上：
 * - 挂载后初始化
 * - option 变化时增量 setOption
 * - 容器尺寸变化自动 resize
 * - 卸载时 dispose
 */
export function useEcharts(
  elRef: Ref<HTMLElement | null>,
  option: Ref<EChartsOption> | (() => EChartsOption),
) {
  const instance = shallowRef<EChartsInstance | null>(null)
  let ro: ResizeObserver | null = null

  const getOption = typeof option === 'function' ? option : () => option.value

  function render() {
    if (!instance.value) return
    instance.value.setOption(getOption(), true)
  }

  onMounted(() => {
    if (!elRef.value) return
    instance.value = echarts.init(elRef.value)
    render()
    ro = new ResizeObserver(() => instance.value?.resize())
    ro.observe(elRef.value)
  })

  if (typeof option !== 'function') {
    watch(option, render, { deep: true })
  }

  onBeforeUnmount(() => {
    ro?.disconnect()
    instance.value?.dispose()
    instance.value = null
  })

  return { instance, render }
}
