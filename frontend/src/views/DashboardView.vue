<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { getDashboard, getDashboardCharts } from '@/api/auth'
import type { Dashboard, DashboardCharts } from '@/types'
import { useToast } from '@/composables/useToast'
import SalesTrendChart from '@/components/charts/SalesTrendChart.vue'
import CategoryPieChart from '@/components/charts/CategoryPieChart.vue'
import HourlyBarChart from '@/components/charts/HourlyBarChart.vue'
import TopItemsBarChart from '@/components/charts/TopItemsBarChart.vue'

const toast = useToast()
const data = ref<Dashboard | null>(null)
const charts = ref<DashboardCharts | null>(null)
const loading = ref(true)

onMounted(async () => {
  try {
    const [dash, chartData] = await Promise.all([getDashboard(), getDashboardCharts(30)])
    data.value = dash
    charts.value = chartData
  } catch (e) {
    toast.error((e as Error).message)
  } finally {
    loading.value = false
  }
})

const cards = () => [
  { icon: '🧾', num: data.value?.today_orders ?? 0, unit: '单', label: '今日订单' },
  { icon: '💰', num: data.value?.today_revenue ?? 0, unit: '元', label: '今日营收' },
  { icon: '📦', num: data.value?.total_orders ?? 0, unit: '单', label: '累计订单' },
  { icon: '💵', num: data.value?.total_revenue ?? 0, unit: '元', label: '累计营收' },
  { icon: '☕', num: data.value?.item_count ?? 0, unit: '款', label: '在库菜品' },
]
</script>

<template>
  <div class="header">
    <div class="header-left">
      <h1>📊 数据看板 <span>猫腻 MORNI COFFEE</span></h1>
    </div>
  </div>

  <div v-if="loading" class="empty-state">加载中...</div>

  <template v-else>
    <div class="cards">
      <div v-for="c in cards()" :key="c.label" class="card-stat">
        <div class="icon">{{ c.icon }}</div>
        <div class="num">{{ c.num }}<span class="unit"> {{ c.unit }}</span></div>
        <div class="label">{{ c.label }}</div>
      </div>
    </div>

    <div class="chart-grid">
      <section class="panel span-2">
        <h3>📈 近 30 天销量趋势</h3>
        <SalesTrendChart v-if="charts" :data="charts.trend" />
      </section>

      <section class="panel">
        <h3>🥧 分类销量占比</h3>
        <CategoryPieChart v-if="charts" :data="charts.category" />
      </section>

      <section class="panel">
        <h3>🏆 热销单品 Top 10</h3>
        <TopItemsBarChart v-if="charts" :data="charts.top_items" />
      </section>

      <section class="panel span-2">
        <h3>🕒 时段订单分布</h3>
        <HourlyBarChart v-if="charts" :data="charts.hourly" />
      </section>
    </div>
  </template>
</template>

<style scoped>
.cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 16px;
  margin-bottom: 24px;
}
.card-stat {
  background: #fff;
  border-radius: 16px;
  padding: 22px;
  box-shadow: 0 2px 16px rgba(61, 43, 31, 0.06);
  position: relative;
  overflow: hidden;
}
.card-stat::after {
  content: '';
  position: absolute;
  top: 0; left: 0; right: 0;
  height: 3px;
  background: linear-gradient(90deg, #d4a373, #b8835a);
}
.card-stat .num { font-size: 30px; font-weight: 800; color: #3d2b1f; line-height: 1.2; }
.card-stat .num .unit { font-size: 16px; font-weight: 400; color: #b8835a; }
.card-stat .label { font-size: 13px; color: #8b7356; margin-top: 6px; letter-spacing: 0.5px; }
.card-stat .icon { font-size: 24px; margin-bottom: 10px; }

.chart-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
}
.chart-grid .span-2 { grid-column: span 2; }
.panel {
  background: #fff;
  border-radius: 16px;
  padding: 18px 20px;
  box-shadow: 0 2px 16px rgba(61, 43, 31, 0.06);
  min-width: 0;
}
.panel h3 {
  font-size: 15px;
  font-weight: 700;
  color: #5c4033;
  margin-bottom: 12px;
  padding-bottom: 10px;
  border-bottom: 1.5px solid #f0ebe4;
}
.empty-state { text-align: center; padding: 24px 0; color: #c0b0a0; font-size: 13px; }

@media (max-width: 1100px) {
  .chart-grid { grid-template-columns: 1fr; }
  .chart-grid .span-2 { grid-column: auto; }
}
@media (max-width: 600px) {
  .cards { grid-template-columns: repeat(2, 1fr); gap: 10px; margin-bottom: 16px; }
  .card-stat { padding: 16px; border-radius: 14px; }
  .card-stat .num { font-size: 24px; }
  .card-stat .icon { font-size: 20px; margin-bottom: 6px; }
  .chart-grid { gap: 12px; }
  .panel { padding: 14px 12px; border-radius: 14px; }
}
</style>
