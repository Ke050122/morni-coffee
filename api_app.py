import os
import sys

# 允许从任意工作目录启动（如容器/预览器），保证同级模块可被导入
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, send_from_directory
from flask_cors import CORS

from models import db, init_config
from menu_bp import init_menu_data
from user_bp import init_admin
from api import api_bp

app = Flask(__name__, static_folder=None)
# 密钥走环境变量；本地缺省用开发值，线上务必设置 SECRET_KEY
app.secret_key = os.environ.get("SECRET_KEY", "morni-cafe-api-dev")

# 线上同源托管前端时不需要 CORS；仅当设置 CORS_ORIGINS（逗号分隔）时才放开
_origins = os.environ.get("CORS_ORIGINS", "").strip()
if _origins:
    CORS(app, resources={r"/api/*": {"origins": [o.strip() for o in _origins.split(",")]}},
         allow_headers=["Content-Type", "Authorization"])

init_config(app)
db.init_app(app)


def _ensure_schema(app):
    """轻量自动迁移：给既有库补上 order.source 列（create_all 不会给已存在的表加列）"""
    from sqlalchemy import inspect, text

    inspector = inspect(db.engine)
    if "order" not in inspector.get_table_names():
        return
    cols = {c["name"] for c in inspector.get_columns("order")}
    if "source" not in cols:
        prep = db.engine.dialect.identifier_preparer
        tbl = prep.quote("order")  # MySQL 用反引号、Postgres 用双引号，方言自适应
        with db.engine.begin() as conn:
            conn.execute(text(
                f"ALTER TABLE {tbl} ADD COLUMN source VARCHAR(20) DEFAULT 'staff'"
            ))
        print("--- 已为 order 表补充 source 列")


with app.app_context():
    db.create_all()
    _ensure_schema(app)
    init_menu_data()
    init_admin()

app.register_blueprint(api_bp, url_prefix="/api")

# ─────────────── 同服托管前端（生产）───────────────
# 部署时把 frontend/dist 拷到后端根目录的 dist/，即可一个服务同时提供页面与 API
DIST_DIR = os.environ.get("FRONTEND_DIST") or os.path.join(os.path.dirname(__file__), "dist")


@app.route("/", defaults={"path": ""})
@app.route("/<path:path>")
def serve_spa(path):
    if path.startswith("api/"):
        return {"code": 404, "message": "接口不存在"}, 404
    if not os.path.isdir(DIST_DIR):
        return {"code": 200, "message": "猫腻 API 已启动；未找到前端构建产物 dist/",
                "hint": "cd frontend && npm run build 后把 dist/ 放到后端根目录"}, 200
    target = os.path.join(DIST_DIR, path)
    if path and os.path.isfile(target):
        return send_from_directory(DIST_DIR, path)
    # 其余路径回落到 index.html，交给前端路由（createWebHistory）
    return send_from_directory(DIST_DIR, "index.html")


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5001))
    app.run(debug=True, port=port)
