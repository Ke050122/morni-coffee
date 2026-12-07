# 猫腻 MORNI COFFEE · 咖啡馆管理系统

前后端分离的咖啡馆点单 / 订单 / 菜单管理后台。

- **前端**：Vue 3 + TypeScript + Vite + Pinia + Vue Router + Axios + ECharts
- **后端**：Flask + SQLAlchemy + MySQL（纯 JSON REST API）

## 目录结构

```
cafe-web/
├── api_app.py          # 后端入口（REST API，端口 5001）
├── api.py              # 所有 /api/* 接口（含看板 SQL 聚合）
├── models.py           # 数据模型（Category / MenuItem / CustomOption / User / Order / OrderItem）
├── menu_bp.py user_bp.py   # 初始化数据（首次启动写入分类/菜品/默认管理员）
├── seed_demo.py        # 演示数据种子（可 --clear 清除）
├── requirements.txt
├── PERFORMANCE.md      # 性能优化报告（前后对比）
├── frontend/           # Vue 3 前端（端口 5173）
│   ├── vitest.config.ts    # 单元测试配置
│   └── src/
│       ├── api/        # Axios 封装 + 各模块接口
│       ├── stores/     # Pinia：auth（登录态）、cart（购物车）
│       ├── router/     # 路由 + 登录守卫
│       ├── views/      # 登录 / 看板 / 菜单 / 订单 / 点单
│       ├── layouts/    # 主框架（顶部导航）
│       ├── components/ # charts/（ECharts 四图）、ui/（Pagination / ToastHost 组件库）
│       ├── composables/# useToast、useEcharts、useForm（表单校验）
│       ├── lib/        # echarts 按需引入
│       └── types/      # TS 类型定义
└── (旧版 Flask + Jinja 模板保留于 templates/ static/，未删，可作对比)
```

## 启动

### 1. 后端（端口 5001）

```bash
cd cafe-web
python -m pip install -r requirements.txt
# 确保本地 MySQL 已建库 cafe_db（或执行项目根目录 cafe_db.sql 导入）
python api_app.py
```

默认管理员：`admin` / `123456`

### 2. 前端（端口 5173）

```bash
cd cafe-web/frontend
npm install
npm run dev          # 开发，已配置 /api 代理到 5001
npm run build        # 生产构建（含 vue-tsc 类型检查）
npm test             # 单元测试（Vitest，19 条）
npx playwright install chromium   # 首次跑 E2E 前装浏览器（一次性）
npm run test:e2e     # Playwright E2E（需后端在跑；会自动拉起前端在 4174）
npm run analyze      # 打包体积可视化（dist/stats.html）
```

打开 http://localhost:5173 ，用上面账号登录。

> 后端若用虚拟环境报找不到 Python，本机直接用系统 `python` 3.11 即可；旧 `.venv` 已失效，可删掉重建。

### 3. 演示数据（可选）

看板图表需要历史订单才有形状。首次仅 1 条真实订单时，可铺演示数据：

```bash
cd cafe-web
python seed_demo.py --days 30   # 铺近 30 天加权演示订单（订单号带 D 标记、备注 [DEMO]）
python seed_demo.py --clear     # 一键清除所有演示订单，真实数据不受影响
```

## 主要接口

| 方法 | 路径 | 说明 |
|---|---|---|
| POST | /api/login | 登录，返回 Bearer token |
| GET | /api/categories | 分类列表 |
| GET | /api/menu/items | 菜单分页（keyword / cat_id） |
| POST/PUT/DELETE | /api/menu/items/:id | 菜单增改删（需登录） |
| GET | /api/menu/orderable | 点单页数据（按分类分组 + 选项） |
| GET | /api/orders | 订单分页 |
| GET | /api/orders/:id | 订单详情（含明细） |
| POST | /api/orders | 下单（需登录） |
| DELETE | /api/orders/:id | 删除订单（需登录） |
| GET | /api/dashboard | 看板统计（SQL 聚合） |
| GET | /api/dashboard/charts | 图表数据：趋势 / 分类占比 / 时段分布 / 热销 Top10（`?days=` 可选） |

## 重构要点（相对旧版）

- 服务端渲染（Jinja 模板）→ 前后端分离 + JSON API
- 原生 JS 手动 DOM 操作购物车 → Vue 响应式 + Pinia `cart` store
- 无鉴权 → Bearer Token + 路由守卫 + Axios 拦截器（401 自动跳登录）
- 全 JS → TypeScript 类型化（实体、接口返回值、表单）
- 路由懒加载 + 组件拆分（分页、Toast）
- 看板：文字榜 → **ECharts 四图**（趋势/分类环形/时段柱状/Top10），按需引入 + 分包（gzip 体积降约 46%）
- 看板统计：Python 全表遍历 → **SQL 聚合**（接口 ~6ms）
- 表单：零散手写校验 → 封装 `useForm` 组合函数（声明式规则 + 内联报错）
- 测试：Vitest + @vue/test-utils 19 条单测（cart / useForm / useToast / Pagination）
