<script setup lang="ts">
import { computed, ref } from 'vue'
import { useEcharts } from '@/composables/useEcharts'
import { palette, type EChartsOption } from '@/lib/echarts'

const props = defineProps<{ data: { name: string; qty: number; revenue: number }[] }>()
const el = ref<HTMLElement | null>(null)

const option = computed<EChartsOption>(() => {
  // 横向柱状图：倒序让销量最高的排在最上方
  const rows = [...props.data].reverse()
  return {
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' },
      formatter: (ps: unknown) => {
        const p = (ps as { name: string; value: number; dataIndex: number }[])[0]
        const rev = rows[p.dataIndex]?.revenue ?? 0
        return `${p.name}<br/>销量 ${p.value} 杯 · 营收 ¥${rev}`
      },
    },
    grid: { left: 12, right: 28, top: 10, bottom: 8, containLabel: true },
    xAxis: { type: 'value', splitLine: { lineStyle: { color: '#f3ece4' } }, axisLabel: { color: '#8b7356' } },
    yAxis: {
      type: 'category',
      data: rows.map((r) => r.name),
      axisLine: { lineStyle: { color: '#e8ddd0' } },
      axisLabel: { color: '#5c4033', width: 130, overflow: 'truncate' },
    },
    series: [
      {
        name: '销量',
        type: 'bar',
        barWidth: '55%',
        itemStyle: { borderRadius: [0, 6, 6, 0], color: palette[0] },
        label: { show: true, position: 'right', color: '#8b7356', formatter: '{c}' },
        data: rows.map((r) => r.qty),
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
.chart-box { width: 100%; height: 360px; }
@media (max-width: 600px) { .chart-box { height: 300px; } }
</style>
