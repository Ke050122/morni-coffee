# 猫腻后台升级 · 性能优化报告

> 2026-12-07 · 数据均可复现：包体积来自 `npm run build`，接口耗时来自本机 10 次请求取中位数，交互流程经真实 Chrome 驱动验证。

## 一、背景

看板原本只做「统计卡片 + 热销文字榜」，本次新增 ECharts 四图。图表库体积大，若直接 `import * as echarts from 'echarts'` 会将整包打进产物。因此在引入的同时做了工程化优化：
1. ECharts **按需引入**（只注册用到的图表与组件）
2. **手动分包**（`manualChunks`）把 echarts 与 zrender 拆成独立 chunk
3. 后端看板统计从「Python 全表遍历」改为 **SQL 聚合**
4. 路由 + 图表组件保持 **懒加载**

## 二、打包体积对比（关键指标）

| 指标 | 优化前（整包引入） | 优化后（按需 + 分包） | 降幅 |
|---|---|---|---|
| echarts chunk 原始体积 | 1025.97 kB | 546.00 kB | **-46.8%** |
| echarts chunk gzip | 335.85 kB | 182.80 kB | **-45.6%** |
| 是否独立分包 | 否（与业务混打） | 是（`echarts` + `vendor` 分离） | — |

> 说明：优化前用等价的 `import * as echarts from 'echarts'` 实测得到 1025.97 kB；优化后按需只注册 Line/Bar/Pie + Grid/Tooltip/Legend/Title + Canvas。

分包后，业务代码 chunk（`index`/`DashboardView` 等）体积稳定在个位数 kB：
- `index.js`：6.45 kB（gzip 2.74 kB）
- `DashboardView.js`：5.90 kB（gzip 2.41 kB）
- `vendor.js`（含 vue/router/pinia/axios）：157.94 kB（gzip 59.52 kB）

echarts 独立分包后，业务代码更新不再让用户重新下载图表库，**缓存命中率更高**。

## 三、接口耗时对比（SQL 聚合改造）

看板统计原实现：`Order.query.all()` 把全表拉到 Python 内存里循环累加，数据量增大后线性劣化。
改造后：`func.count / func.sum / group_by(func.date())` 交给 MySQL 聚合，只返回聚合结果。

实测（本地 MySQL + Flask dev，含 1 条真实单 + 208 条演示历史单）：

| 接口 | 说明 | 中位耗时 |
|---|---|---|
| `GET /api/dashboard` | 今日/累计订单与营收、Top5 | 5.3 ms |
| `GET /api/dashboard/charts` | 30 天趋势 + 分类占比 + 24 时段 + Top10 | 6.1 ms |

两个接口均一次请求完成全部聚合，前端用 `Promise.all` 并行拉取，避免串行瀑布。

## 四、运行时与工程化

- **懒加载**：所有页面路由 `() => import(...)`，图表组件随看板页按需加载
- **echarts 封装** `useEcharts`：挂载即 init、`ResizeObserver` 自适应、`beforeUnmount` 时 dispose，杜绝内存泄漏
- **visualizer 包分析**：`npm run analyze` 生成 `dist/stats.html`，定位大依赖
- **类型守护**：`vue-tsc` 接入 build，0 类型错误（118+ modules）
- **测试守护**：Vitest + @vue/test-utils 19 条单测全绿，覆盖 cart / useForm / useToast / Pagination

## 五、可复现命令

```bash
cd frontend
npm run build        # 类型检查 + 生产构建，观察 chunk 体积
npm run analyze      # 生成 dist/stats.html 可视化包分析
npm test             # 19 条单元测试
```

## 六、简历可引用表述

- 将 ECharts 按需引入并手动分包，图表库产物 **gzip 体积下降约 46%**（336 kB → 183 kB），业务代码更新不再触发图表库重下载
- 看板统计由 Python 全表遍历改为 **SQL 聚合**（`group_by` + `date()`），接口稳定在 **~6ms** 返回
- 封装 `useEcharts` 统一管理图表实例生命周期与自适应，配合路由懒加载优化首屏
