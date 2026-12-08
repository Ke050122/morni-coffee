import os

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

# 本地开发默认用 MySQL；线上通过环境变量 DATABASE_URL 覆盖（Render 设为 Postgres）
_LOCAL_DEFAULT = "mysql+pymysql://root:123456@localhost:3306/cafe_db"


def _database_uri() -> str:
    url = os.environ.get("DATABASE_URL", "").strip()
    if not url:
        return _LOCAL_DEFAULT
    # Render / Heroku 风格的 postgres:// 需改写为 postgresql://
    if url.startswith("postgres://"):
        url = url.replace("postgres://", "postgresql://", 1)
    # 显式指定 psycopg2 驱动，避免 SQLAlchemy 默认去找未安装的 psycopg(v3)
    if url.startswith("postgresql://"):
        url = url.replace("postgresql://", "postgresql+psycopg2://", 1)
    return url


def init_config(app):
    uri = _database_uri()

    # SQLite 兜底时确保数据文件目录存在
    if uri.startswith("sqlite"):
        path = uri.split("sqlite:///", 1)[-1]
        if path and path != ":memory:":
            os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)

    app.config["SQLALCHEMY_DATABASE_URI"] = uri
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False


class Category(db.Model):
    __tablename__ = "category"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    icon = db.Column(db.String(20), default="☕")
    sort_order = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.now)
    items = db.relationship("MenuItem", backref="category_ref", lazy="dynamic")


class MenuItem(db.Model):
    __tablename__ = "menu_item"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey("category.id"))
    price = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(500))
    is_featured = db.Column(db.Boolean, default=False)
    is_available = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.now)


class CustomOption(db.Model):
    __tablename__ = "custom_option"
    id = db.Column(db.Integer, primary_key=True)
    option_type = db.Column(db.String(20), nullable=False)
    label = db.Column(db.String(50), nullable=False)
    price = db.Column(db.Integer, default=0)
    sort_order = db.Column(db.Integer, default=0)


class User(db.Model):
    __tablename__ = "user"
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    real_name = db.Column(db.String(50))
    create_time = db.Column(db.DateTime, default=datetime.now)


class Order(db.Model):
    __tablename__ = "order"

    id = db.Column(db.Integer, primary_key=True)
    order_no = db.Column(db.String(30), unique=True, nullable=False, comment="订单号")
    member_name = db.Column(db.String(50), default="散客", comment="顾客名")
    total_price = db.Column(db.Float, default=0.0, comment="总价")
    discount = db.Column(db.Float, default=0.0, comment="折扣")
    final_price = db.Column(db.Float, default=0.0, comment="实付")
    payment = db.Column(db.String(20), default="微信", comment="支付方式")
    note = db.Column(db.String(500), comment="备注")
    source = db.Column(db.String(20), default="staff", comment="来源: staff / customer")
    created_at = db.Column(db.DateTime, default=datetime.now, comment="下单时间")

    items = db.relationship("OrderItem", backref="order_ref", lazy="dynamic",
                            cascade="all, delete-orphan")


class OrderItem(db.Model):
    __tablename__ = "order_item"

    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey("order.id"), nullable=False)
    item_name = db.Column(db.String(100), nullable=False, comment="商品名")
    quantity = db.Column(db.Integer, default=1, comment="数量")
    unit_price = db.Column(db.Float, comment="单价")
    sweetness = db.Column(db.String(20), comment="甜度")
    temperature = db.Column(db.String(20), comment="温度")
    add_ons = db.Column(db.String(200), comment="加料")
    subtotal = db.Column(db.Float, comment="小计")
