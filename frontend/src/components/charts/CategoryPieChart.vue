<script setup lang="ts">
import { computed, onMounted, onBeforeUnmount, ref } from 'vue'
import { useEcharts } from '@/composables/useEcharts'
import { palette, type EChartsOption } from '@/lib/echarts'
import type { CategorySales } from '@/types'

const props = defineProps<{ data: CategorySales[] }>()
const el = ref<HTMLElement | null>(null)

// 窄屏把图例放到底部，避免与环形图挤在一起
const isNarrow = ref(false)
let mq: MediaQueryList | null = null
const syncNarrow = () => (isNarrow.value = !!mq?.matches)

onMounted(() => {
  mq = window.matchMedia('(max-width: 600px)')
  syncNarrow()
  mq.addEventListener('change', syncNarrow)
})
onBeforeUnmount(() => mq?.removeEventListener('change', syncNarrow))

const option = computed<EChartsOption>(() => ({
  color: palette,
  tooltip: { trigger: 'item', formatter: '{b}: {c} 杯 ({d}%)' },
  legend: isNarrow.value
    ? { type: 'scroll', orient: 'horizontal', bottom: 0, left: 'center', textStyle: { color: '#8b7356', fontSize: 11 } }
    : { type: 'scroll', orient: 'vertical', right: 6, top: 'center', textStyle: { color: '#8b7356' } },
  series: [
    {
      name: '分类销量',
      type: 'pie',
      radius: isNarrow.value ? ['40%', '62%'] : ['45%', '72%'],
      center: isNarrow.value ? ['50%', '42%'] : ['38%', '50%'],
      avoidLabelOverlap: true,
      itemStyle: { borderColor: '#fff', borderWidth: 2, borderRadius: 6 },
      label: { show: false },
      emphasis: { label: { show: true, fontSize: 13, fontWeight: 700, color: '#5c4033' } },
      data: props.data.map((d) => ({ name: d.name, value: d.qty })),
    },
  ],
}))

useEcharts(el, option)
</script>

<template>
  <div ref="el" class="chart-box"></div>
</template>

<style scoped>
.chart-box { width: 100%; height: 300px; }
@media (max-width: 600px) { .chart-box { height: 260px; } }
</style>
