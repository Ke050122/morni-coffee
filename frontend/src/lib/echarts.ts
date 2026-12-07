// ECharts 按需引入：只注册用到的图表与组件，显著减小打包体积
import * as echarts from 'echarts/core'
import { BarChart, LineChart, PieChart } from 'echarts/charts'
import {
  GridComponent,
  LegendComponent,
  TitleComponent,
  TooltipComponent,
} from 'echarts/components'
import { LabelLayout, UniversalTransition } from 'echarts/features'
import { CanvasRenderer } from 'echarts/renderers'

echarts.use([
  BarChart,
  LineChart,
  PieChart,
  GridComponent,
  LegendComponent,
  TitleComponent,
  TooltipComponent,
  LabelLayout,
  UniversalTransition,
  CanvasRenderer,
])

export { echarts }
export type EChartsOption = echarts.EChartsCoreOption
export type EChartsInstance = ReturnType<typeof echarts.init>

/** 猫腻咖啡主题色板 */
export const palette = ['#b8835a', '#d4a373', '#8b7356', '#c0392b', '#e0c3a0', '#5c4033', '#a67c52', '#d9b382']
