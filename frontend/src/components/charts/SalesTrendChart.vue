<script setup lang="ts">
import { computed, ref } from 'vue'
import { useEcharts } from '@/composables/useEcharts'
import { palette, type EChartsOption } from '@/lib/echarts'
import type { TrendPoint } from '@/types'

const props = defineProps<{ data: TrendPoint[] }>()
const el = ref<HTMLElement | null>(null)

const option = computed<EChartsOption>(() => {
  const dates = props.data.map((d) => d.date.slice(5))
  return {
    color: [palette[0], palette[3]],
    tooltip: { trigger: 'axis' },
    legend: { data: ['订单数', '营收(元)'], right: 10, top: 0 },
    grid: { left: 12, right: 16, top: 36, bottom: 8, containLabel: true },
    xAxis: {
      type: 'category',
      data: dates,
      boundaryGap: false,
      axisLine: { lineStyle: { color: '#e8ddd0' } },
      axisLabel: { color: '#8b7356' },
    },
    yAxis: [
      { type: 'value', name: '订单', splitLine: { lineStyle: { color: '#f3ece4' } }, axisLabel: { color: '#8b7356' } },
      { type: 'value', name: '营收', splitLine: { show: false }, axisLabel: { color: '#8b7356' } },
    ],
    series: [
      {
        name: '订单数',
        type: 'line',
        smooth: true,
        symbolSize: 6,
        data: props.data.map((d) => d.orders),
        areaStyle: { opacity: 0.12 },
      },
      {
        name: '营收(元)',
        type: 'line',
        smooth: true,
        yAxisIndex: 1,
        symbolSize: 6,
        data: props.data.map((d) => d.revenue),
      },
    ],
  }
})

useEcharts(el, option)
</script>

<template>
  <div ref="el" class="chart-box"></div>
</template>

<style scoped>
.chart-box { width: 100%; height: 300px; }
@media (max-width: 600px) { .chart-box { height: 240px; } }
</style>
