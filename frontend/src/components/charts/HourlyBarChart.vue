<script setup lang="ts">
import { computed, ref } from 'vue'
import { useEcharts } from '@/composables/useEcharts'
import { palette, type EChartsOption } from '@/lib/echarts'
import type { HourlySales } from '@/types'

const props = defineProps<{ data: HourlySales[] }>()
const el = ref<HTMLElement | null>(null)

const option = computed<EChartsOption>(() => ({
  color: [palette[1]],
  tooltip: { trigger: 'axis', formatter: '{b}时: {c} 单' },
  grid: { left: 12, right: 16, top: 20, bottom: 8, containLabel: true },
  xAxis: {
    type: 'category',
    data: props.data.map((h) => `${h.hour}`),
    axisLine: { lineStyle: { color: '#e8ddd0' } },
    axisLabel: { color: '#8b7356', interval: 1 },
  },
  yAxis: { type: 'value', name: '单量', splitLine: { lineStyle: { color: '#f3ece4' } }, axisLabel: { color: '#8b7356' } },
  series: [
    {
      name: '订单数',
      type: 'bar',
      barWidth: '60%',
      itemStyle: { borderRadius: [4, 4, 0, 0] },
      data: props.data.map((h) => h.orders),
    },
  ],
}))

useEcharts(el, option)
</script>

<template>
  <div ref="el" class="chart-box"></div>
</template>

<style scoped>
.chart-box { width: 100%; height: 280px; }
@media (max-width: 600px) { .chart-box { height: 220px; } }
</style>
