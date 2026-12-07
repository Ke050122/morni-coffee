# 猫腻 MORNI COFFEE · 部署上线指南（Render + Postgres）

> 目标：一个 HTTPS 链接，能登录、能点单、能看看板。前后端同源，Flask 同时托管 API 与 Vue 静态页。
>
> 本仓库已准备好：多阶段 `Dockerfile`、`render.yaml` 蓝图、env 化配置、跨库兼容（MySQL / SQLite / Postgres 都可跑）。

---

## 0. 架构一览

```
浏览器 ──HTTPS──> Render Web 服务（Docker）
                    ├─ gunicorn 跑 Flask（api_app:app）
                    ├─ /api/*        → REST 接口
                    └─ 其余路径       → 托管前端 dist/（SPA 回落 index.html）
                         │
                         └──> Render Postgres（DATABASE_URL 注入）
```

密钥、数据库连接全部走环境变量，代码里没有硬编码凭据。

---

## 1. 本地先跑一遍"生产模式"（可选，但推荐）

不用 Docker 也能验证同源托管这条路：

```bash
cd cafe-web

# 1) 构建前端
cd frontend && npm ci && npm run build && cd ..

# 2) 用 SQLite + 本地托管验证（等价线上）
export DATABASE_URL="sqlite:///C:/绝对路径/cafe-web/local.db"
export SECRET_KEY="dev-secret"
export FRONTEND_DIST="C:/绝对路径/cafe-web/frontend/dist"
python api_app.py        # 打开 http://127.0.0.1:5001
```

能登录（admin / 123456）、刷新任意子路由不 404 即 OK。

> 有 Docker 的话，直接 `docker build -t morni . && docker run -p 5001:5001 -e SECRET_KEY=xxx -e DATABASE_URL=... morni`。

---

## 2. 代码推到 GitHub

Render 从 GitHub 拉代码部署。在本机（项目根 `cafe-web/`）：

```bash
git init
git add .
git commit -m "feat: 生产化配置 + 部署物（Render/Postgres）"
# 先在 GitHub 网页新建一个空仓库，例如 morni-coffee，然后：
git remote add origin https://github.com/<你的用户名>/morni-coffee.git
git branch -M main
git push -u origin main
```

`.gitignore` 已排除 `node_modules/`、`dist/`、`.env`、`*.db`，不会误传。

---

## 3. 在 Render 部署（推荐：蓝图一键）

1. 注册/登录 <https://render.com>（可用 GitHub 账号登录）。
2. 新版控制台顶部 **New +** → **Blueprint**。
3. 选中你刚推的 `morni-coffee` 仓库 → Render 自动读取 `render.yaml`，会创建：
   - 一个 **Web 服务** `morni-coffee`（Docker 构建）
   - 一个 **Postgres** 数据库 `morni-db`（free）
4. 点 **Apply / Create**。首次构建约 3–6 分钟（装 Node、构建前端、装 Python 依赖）。
5. 构建完成后，打开服务 URL（形如 `https://morni-coffee.onrender.com`）→ 自动初始化建表 + 灌菜单 + 建管理员 → 用 **admin / 123456** 登录。

### 或者：不用蓝图，手动建

- **New + → Postgres**，建库 `cafe_db`，记下 **Internal Database URL**。
- **New + → Web Service** → 连 GitHub 仓库 → 运行时选 **Docker**。
- 环境变量里加：
  - `SECRET_KEY` = 一段随机串（`python -c "import secrets;print(secrets.token_hex(32))"`）
  - `DATABASE_URL` = 上一步的 Postgres 连接串
- 部署即可。

---

## 4. 验证清单（上线后逐条点）

- [ ] 首页能打开，自动跳登录
- [ ] admin / 123456 能登录
- [ ] 看板四个图有渲染（空库时数字为 0，属正常）
- [ ] 点单 → 加几杯 → 提交订单成功
- [ ] 在 `/dashboard` 直接刷新浏览器，**不 404**（SPA 回落生效）
- [ ] 手机打开链接，导航是可点开的汉堡菜单

想让看板"有数据感"，可远程给线上库铺演示单（本地执行，指向线上库）：

```bash
DATABASE_URL="<Render 的 External Database URL>" python seed_demo.py --days 30
```

> 注意用 **External** URL（本机能连），不是 Internal。真实展示建议删掉演示单：`--clear`。

---

## 5. 常见坑

| 现象 | 原因 / 解决 |
|---|---|
| 构建失败 `npm ci` 报错 | `frontend/package-lock.json` 没提交。确保它被 git 跟踪。 |
| 打开显示 JSON `{code:200,...未找到 dist/}` | 前端没构建进镜像。确认 Dockerfile 的 `COPY --from=frontend /fe/dist ./dist` 生效。 |
| 刷新子路由 404 | 正常应被 Flask 回落到 index.html；若用了平台自带静态托管（没走我们服务）则会 404 —— 本方案走 Flask，没问题。 |
| 登录 401 / 数据没落库 | `DATABASE_URL` 没设或连不上；确认 Render 里该变量已注入、库在运行。 |
| free 实例休眠 | Render 免费 Web 服务闲置后会休眠，首次访问冷启动约 30–60s，属正常。 |
| 想改端口 | Render 注入 `PORT`；Dockerfile 已用 `$PORT`，无需改。 |

---

## 6. 安全与生产注意（已处理 / 可选增强）

已处理：
- `SECRET_KEY` 走环境变量，不再硬编码
- CORS 默认关闭（同源托管），仅 `CORS_ORIGINS` 设置时放开
- `debug=True` 只在 `python api_app.py` 本地运行时生效；gunicorn 下不触发
- 数据库连接串走 `DATABASE_URL`，`postgres://` 自动改写为 `postgresql://`

可选增强（不在本次范围，面试可当谈资）：
- 把默认管理员密码改成非 123456（在 `user_bp.init_admin` 里换）
- 用 Alembic/Flask-Migrate 管理表结构迁移，替代 `create_all`
- 加 `/healthz` 探针、结构化日志、限流
- 演示数据与真实数据分离（`seed_demo.py` 的 `[DEMO]` 标记已可批量清除）
