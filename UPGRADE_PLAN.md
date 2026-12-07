# 猫腻后台升级计划（四项全做）

> 目标：在现有 Vue3+TS+Pinia+Router+Vite + Flask REST + MySQL 基础上，落地计划文档 08 的最高优先项及其余三项，产出可直接写进简历的成果。

## 环境事实（已验证）
- 后端：系统 `python` 3.11（含 flask/pymysql 等依赖）可跑，端口 5001，MySQL 3306 在跑
- ⚠️ `.venv` 已损坏（指向失效的 D:\Anaconda3）——升级会顺手修（README 里写清用系统 python 或重建 venv）
- 现有仅 **1 条订单**，图表会空白 → 需演示种子数据
- 前端：Vue 3.5 / Vue Router 5 / Pinia 4 / Vite 8 / vue-tsc 3；未装 echarts、vitest、playwright

## 阶段一：ECharts 数据看板（重点）
**后端** `api.py`
- 新增聚合接口 `GET /api/dashboard/charts`，用 SQL 聚合（避免全表 `Order.query.all()`）：
  - `trend`：近 14 天每日订单数 + 营收（按日期分组）
  - `category`：各分类销量占比（OrderItem↔MenuItem 按 name 关联分类；名称对不上归「其他」）
  - `hourly`：24 小时时段订单分布（热力/柱状）
  - `top_items`：热销 Top10（含销量 + 营收）
- 顺手优化现有 `/dashboard` 统计改为 SQL 聚合

**前端**
- `npm i echarts`；封装 `src/composables/useEcharts.ts`（挂载/自适应/销毁，按需 import 控制包体积）
- 新增组件 `src/components/charts/`：`SalesTrendChart.vue`、`CategoryPieChart.vue`、`HourlyBarChart.vue`、`TopItemsBarChart.vue`
- `DashboardView.vue` 接入四图，响应式布局；保留原统计卡片
- `src/api/auth.ts` + `types/index.ts` 增加 `getCharts()` 与对应类型

## 阶段二：性能优化报告
- `/dashboard` 全表拉取 → SQL 聚合（`func.count/sum`、`group_by`、`date()`）
- ECharts 按需引入（`echarts/core` + 单独 chart/component），避免整包
- 路由懒加载已具备，核对并确保图表组件也懒加载
- `vite build` 用 `rollup-plugin-visualizer` 出包分析；`build.rollupOptions.manualChunks` 把 echarts 单独分包
- 产出 `PERFORMANCE.md`：优化前后 build 产物大小、接口响应耗时对比（脚本 + 数字）

## 阶段三：补测试
- 装 `vitest @vue/test-utils jsdom @vitest/coverage-v8`；`vite.config.ts` 加 test 配置
- 单元测试：
  - `stores/cart.ts`（parsePrice / add / remove / update / total）
  - `composables/useToast.ts`
  - 新 `useForm` 校验组合函数（阶段四）
  - `components/Pagination.vue`
- E2E：装 `@playwright/test`，把原 CDP 脚本固化成 `e2e/` 用例（登录→看板→点单→下单→详情→守卫拦截）
- `package.json` 加 `test` / `test:unit` / `test:e2e` 脚本

## 阶段四：表单校验 + 组件库
- 封装 `src/composables/useForm.ts`（字段规则：required / min / pattern / custom，返回 errors + validate + validateField），带单测
- `MenuFormView.vue`、`OrderCreateView.vue` 接入，去掉零散 `if (!xx) toast` 手写校验，错误内联展示
- 组件库雏形 `src/components/ui/`：把 `Pagination.vue`、`Toast` 抽成带 props 类型 + index 桶文件；补基础单测
- （保持轻量，不强行做完整 npm 包）

## 验证与交付
- 后端：`python api_app.py` + curl 验证新接口
- 前端：`npm run build`（vue-tsc 0 错）+ 浏览器实测看板四图渲染
- 测试：`npm run test:unit` 全绿；Playwright 主流程通过
- 文档：`README-api.md` 补新接口；新增 `PERFORMANCE.md`；更新 `07-猫腻后台重构成果.md` 升级记录
- 简历条目补充（写进成果文档，不直接改 resume.tex，除非你要）

## 演示数据
- 新增 `seed_demo.py`（幂等、可 `--clear`）：为近 14 天多时段、多分类铺约 60–120 单，让趋势/占比/时段图有真实形状；真实数据仅 1 单不受影响（标记可区分）
