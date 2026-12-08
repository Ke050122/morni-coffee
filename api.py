from functools import wraps
from datetime import datetime, timedelta
import random

from flask import Blueprint, request, jsonify, current_app
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
from werkzeug.security import check_password_hash
from sqlalchemy import func

from models import db, Category, MenuItem, CustomOption, User, Order, OrderItem

api_bp = Blueprint("api", __name__)

TOKEN_MAX_AGE = 60 * 60 * 24 * 7  # 7 天


# ──────────────────── 工具函数 ────────────────────
def _serializer():
    return URLSafeTimedSerializer(current_app.secret_key, salt="morni-auth")


def make_token(user):
    return _serializer().dumps({"uid": user.id, "username": user.username})


def current_user_from_request():
    auth = request.headers.get("Authorization", "")
    if not auth.startswith("Bearer "):
        return None
    token = auth[7:]
    try:
        data = _serializer().loads(token, max_age=TOKEN_MAX_AGE)
    except (BadSignature, SignatureExpired):
        return None
    return User.query.get(data.get("uid"))


def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if current_user_from_request() is None:
            return jsonify({"code": 401, "message": "未登录或登录已过期"}), 401
        return fn(*args, **kwargs)
    return wrapper


def ok(data=None, message="ok"):
    return jsonify({"code": 200, "message": message, "data": data})


def fail(message, code=400):
    return jsonify({"code": code, "message": message}), code


def parse_price(price_str):
    """从价格字符串（如 'M 15 / L 18'）中提取最后一个数字"""
    if price_str is None:
        return 15.0
    for p in reversed(str(price_str).replace("（", " ").replace("）", " ").split()):
        try:
            return float(p)
        except ValueError:
            continue
    return 15.0


def gen_order_no():
    now = datetime.now()
    return f"NN{now.strftime('%y%m%d%H%M')}{random.randint(1000, 9999)}"


# ──────────────────── 序列化 ────────────────────
def category_to_dict(c):
    return {"id": c.id, "name": c.name, "icon": c.icon, "sort_order": c.sort_order}


def item_to_dict(it):
    return {
        "id": it.id,
        "name": it.name,
        "category_id": it.category_id,
        "category": it.category_ref.name if it.category_ref else None,
        "category_icon": it.category_ref.icon if it.category_ref else "☕",
        "price": it.price,
        "description": it.description or "",
        "is_featured": it.is_featured,
        "is_available": it.is_available,
    }


def option_to_dict(o):
    return {"id": o.id, "type": o.option_type, "label": o.label, "price": o.price}


def order_to_dict(o, with_items=False):
    d = {
        "id": o.id,
        "order_no": o.order_no,
        "member_name": o.member_name,
        "total_price": round(o.total_price or 0, 2),
        "discount": round(o.discount or 0, 2),
        "final_price": round(o.final_price or 0, 2),
        "payment": o.payment,
        "note": o.note or "",
        "source": o.source or "staff",
        "created_at": o.created_at.strftime("%Y-%m-%d %H:%M"),
    }
    if with_items:
        d["items"] = [
            {
                "id": oi.id,
                "item_name": oi.item_name,
                "quantity": oi.quantity,
                "unit_price": oi.unit_price,
                "sweetness": oi.sweetness or "",
                "temperature": oi.temperature or "",
                "add_ons": oi.add_ons or "",
                "subtotal": round(oi.subtotal or 0, 2),
            }
            for oi in o.items
        ]
    return d


# ──────────────────── 鉴权 ────────────────────
@api_bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    username = (data.get("username") or "").strip()
    password = (data.get("password") or "").strip()
    if not username or not password:
        return fail("账号和密码不能为空")

    user = User.query.filter_by(username=username).first()
    if user is None or not check_password_hash(user.password, password):
        return fail("账号或密码错误", 401)

    return ok({"token": make_token(user), "username": user.username,
               "real_name": user.real_name or user.username})


@api_bp.get("/me")
@login_required
def me():
    user = current_user_from_request()
    return ok({"username": user.username, "real_name": user.real_name or user.username})


# ──────────────────── 分类 ────────────────────
@api_bp.get("/categories")
def list_categories():
    cats = Category.query.order_by(Category.sort_order).all()
    return ok([category_to_dict(c) for c in cats])


# ──────────────────── 菜单 ────────────────────
@api_bp.get("/menu/items")
def list_menu_items():
    page = request.args.get("page", 1, type=int)
    size = request.args.get("size", 12, type=int)
    keyword = request.args.get("keyword", "").strip()
    cat_id = request.args.get("cat_id", type=int)

    query = MenuItem.query
    if keyword:
        query = query.filter(MenuItem.name.like(f"%{keyword}%"))
    if cat_id:
        query = query.filter(MenuItem.category_id == cat_id)

    total = query.count()
    items = (query.order_by(MenuItem.category_id, MenuItem.id)
             .offset((page - 1) * size).limit(size).all())
    return ok({"items": [item_to_dict(i) for i in items],
               "total": total, "page": page, "size": size})


@api_bp.get("/menu/items/<int:item_id>")
def get_menu_item(item_id):
    it = MenuItem.query.get(item_id)
    if not it:
        return fail("菜品不存在", 404)
    return ok(item_to_dict(it))


@api_bp.post("/menu/items")
@login_required
def create_menu_item():
    data = request.get_json(silent=True) or {}
    if not data.get("name") or not data.get("price"):
        return fail("品名和价格不能为空")
    it = MenuItem(
        name=data["name"],
        category_id=data.get("category_id"),
        price=data["price"],
        description=data.get("description", ""),
        is_featured=bool(data.get("is_featured", False)),
        is_available=bool(data.get("is_available", True)),
    )
    db.session.add(it)
    db.session.commit()
    return ok(item_to_dict(it), "创建成功")


@api_bp.put("/menu/items/<int:item_id>")
@login_required
def update_menu_item(item_id):
    it = MenuItem.query.get(item_id)
    if not it:
        return fail("菜品不存在", 404)
    data = request.get_json(silent=True) or {}
    it.name = data.get("name", it.name)
    it.category_id = data.get("category_id", it.category_id)
    it.price = data.get("price", it.price)
    it.description = data.get("description", it.description)
    it.is_featured = bool(data.get("is_featured", it.is_featured))
    it.is_available = bool(data.get("is_available", it.is_available))
    db.session.commit()
    return ok(item_to_dict(it), "保存成功")


@api_bp.delete("/menu/items/<int:item_id>")
@login_required
def delete_menu_item(item_id):
    it = MenuItem.query.get(item_id)
    if not it:
        return fail("菜品不存在", 404)
    db.session.delete(it)
    db.session.commit()
    return ok(None, "删除成功")


@api_bp.get("/menu/options")
def list_options():
    opts = CustomOption.query.order_by(CustomOption.sort_order).all()
    return ok([option_to_dict(o) for o in opts])


@api_bp.get("/menu/orderable")
def orderable_menu():
    """点单页：按分类分组的在售菜品 + 自定义选项"""
    cats = Category.query.order_by(Category.sort_order).all()
    groups = []
    for c in cats:
        items = MenuItem.query.filter_by(category_id=c.id, is_available=True).all()
        if items:
            groups.append({"category": category_to_dict(c),
                           "items": [item_to_dict(i) for i in items]})
    opts = CustomOption.query.order_by(CustomOption.sort_order).all()
    return ok({
        "groups": groups,
        "sweetness": [option_to_dict(o) for o in opts if o.option_type == "sweetness"],
        "temp": [option_to_dict(o) for o in opts if o.option_type == "temp"],
        "add_ons": [option_to_dict(o) for o in opts if o.option_type == "add_on"],
    })


# ──────────────────── 顾客端（公开，无需登录）────────────────────
@api_bp.get("/public/menu")
def public_menu():
    """顾客自助点单：公开菜单（只在售菜品）"""
    return orderable_menu()


@api_bp.post("/public/orders")
def create_customer_order():
    """顾客自助下单：免登录，订单来源标记为 customer"""
    data = request.get_json(silent=True) or {}
    result = _create_order(data, source="customer")
    if isinstance(result, tuple):
        return fail(result[0], result[1])
    o = result
    # 顾客视图：只回传必要信息，避免暴露内部字段
    return ok({
        "order_no": o.order_no,
        "member_name": o.member_name,
        "final_price": round(o.final_price or 0, 2),
        "payment": o.payment,
        "created_at": o.created_at.strftime("%Y-%m-%d %H:%M"),
        "items": [
            {"item_name": oi.item_name, "quantity": oi.quantity,
             "subtotal": round(oi.subtotal or 0, 2)}
            for oi in o.items
        ],
    }, "下单成功")


# ──────────────────── 订单 ────────────────────
@api_bp.get("/orders")
def list_orders():
    page = request.args.get("page", 1, type=int)
    size = request.args.get("size", 15, type=int)
    keyword = request.args.get("keyword", "").strip()

    query = Order.query
    if keyword:
        query = query.filter(Order.order_no.like(f"%{keyword}%"))
    total = query.count()
    orders = (query.order_by(Order.created_at.desc())
              .offset((page - 1) * size).limit(size).all())
    return ok({"orders": [order_to_dict(o) for o in orders],
               "total": total, "page": page, "size": size})


@api_bp.get("/orders/<int:order_id>")
def get_order(order_id):
    o = Order.query.get(order_id)
    if not o:
        return fail("订单不存在", 404)
    return ok(order_to_dict(o, with_items=True))


def _create_order(data, source="staff"):
    """创建订单（店员端与顾客端共用）。成功返回 Order，失败返回 (msg, code) 元组。"""
    raw_items = data.get("items") or []
    if not raw_items:
        return ("请至少添加一个商品", 400)
    if not isinstance(raw_items, list):
        return ("订单明细格式错误", 400)

    order = Order(
        order_no=gen_order_no(),
        member_name=(data.get("member_name") or "").strip()[:50] or "散客",
        payment=data.get("payment", "微信"),
        note=(data.get("note") or "")[:500],
        source=source,
    )
    addon_prices = {o.label: o.price
                    for o in CustomOption.query.filter_by(option_type="add_on").all()}

    total = 0.0
    for ri in raw_items:
        menu_item = MenuItem.query.get(ri.get("item_id"))
        if not menu_item or not menu_item.is_available:
            continue
        qty = max(1, min(int(ri.get("qty", 1)), 99))
        unit_price = parse_price(menu_item.price)
        add_on = ri.get("add_on", "") or ""
        subtotal = (unit_price + addon_prices.get(add_on, 0)) * qty
        total += subtotal
        order.items.append(OrderItem(
            item_name=menu_item.name,
            quantity=qty,
            unit_price=unit_price,
            sweetness=ri.get("sweetness", ""),
            temperature=ri.get("temp", ""),
            add_ons=add_on,
            subtotal=round(subtotal, 2),
        ))

    if not order.items:
        return ("订单中没有有效商品", 400)

    order.total_price = round(total, 2)
    order.final_price = round(total, 2)
    db.session.add(order)
    db.session.commit()
    return order


@api_bp.post("/orders")
@login_required
def create_order():
    data = request.get_json(silent=True) or {}
    result = _create_order(data, source="staff")
    if isinstance(result, tuple):
        return fail(result[0], result[1])
    return ok(order_to_dict(result, with_items=True), "下单成功")


@api_bp.delete("/orders/<int:order_id>")
@login_required
def delete_order(order_id):
    o = Order.query.get(order_id)
    if not o:
        return fail("订单不存在", 404)
    db.session.delete(o)
    db.session.commit()
    return ok(None, "删除成功")


# ──────────────────── 数据看板 ────────────────────
def _top_items(limit=5):
    """热销单品：按累计销量聚合（SQL GROUP BY）"""
    rows = (
        db.session.query(
            OrderItem.item_name.label("name"),
            func.sum(OrderItem.quantity).label("qty"),
            func.sum(OrderItem.subtotal).label("revenue"),
        )
        .group_by(OrderItem.item_name)
        .order_by(func.sum(OrderItem.quantity).desc())
        .limit(limit)
        .all()
    )
    return [{"name": r.name, "qty": int(r.qty or 0), "revenue": round(float(r.revenue or 0), 1)}
            for r in rows]


@api_bp.get("/dashboard")
def dashboard():
    today = datetime.now().date()
    today_start = datetime.combine(today, datetime.min.time())
    tomorrow_start = today_start + timedelta(days=1)

    today_row = (
        db.session.query(func.count(Order.id), func.coalesce(func.sum(Order.final_price), 0))
        .filter(Order.created_at >= today_start, Order.created_at < tomorrow_start)
        .one()
    )
    total_row = (
        db.session.query(func.count(Order.id), func.coalesce(func.sum(Order.final_price), 0))
        .one()
    )

    return ok({
        "today_orders": int(today_row[0] or 0),
        "today_revenue": round(float(today_row[1] or 0), 1),
        "total_orders": int(total_row[0] or 0),
        "total_revenue": round(float(total_row[1] or 0), 1),
        "item_count": MenuItem.query.count(),
        "member_count": 0,  # 会员模块尚未上线
        "top_items": _top_items(5),
    })


@api_bp.get("/dashboard/charts")
def dashboard_charts():
    """看板图表聚合：趋势 / 分类占比 / 时段分布 / 热销 Top10（全部 SQL 聚合）"""
    days = request.args.get("days", 14, type=int)
    days = max(1, min(days, 60))
    today = datetime.now().date()
    start = today - timedelta(days=days - 1)
    start_dt = datetime.combine(start, datetime.min.time())

    # ── 销量趋势（只取时间窗内的行，在 Python 里按天分桶，跨库兼容）──
    rows = (
        db.session.query(Order.created_at, Order.final_price)
        .filter(Order.created_at >= start_dt)
        .all()
    )
    by_day = {}
    for created_at, final_price in rows:
        if not created_at:
            continue
        key = created_at.strftime("%Y-%m-%d")
        cnt, rev = by_day.get(key, (0, 0.0))
        by_day[key] = (cnt + 1, rev + float(final_price or 0))
    trend = []
    for i in range(days):
        d = start + timedelta(days=i)
        cnt, rev = by_day.get(d.strftime("%Y-%m-%d"), (0, 0.0))
        trend.append({"date": d.strftime("%Y-%m-%d"), "orders": cnt, "revenue": round(rev, 1)})

    # ── 分类销量占比：明细按品名 join 到菜品 → 分类 ──
    cat_rows = (
        db.session.query(
            func.coalesce(Category.name, "其他").label("cat"),
            func.sum(OrderItem.quantity).label("qty"),
        )
        .select_from(OrderItem)
        .outerjoin(MenuItem, MenuItem.name == OrderItem.item_name)
        .outerjoin(Category, Category.id == MenuItem.category_id)
        .group_by(func.coalesce(Category.name, "其他"))
        .order_by(func.sum(OrderItem.quantity).desc())
        .all()
    )
    category = [{"name": r.cat, "qty": int(r.qty or 0)} for r in cat_rows]

    # ── 时段分布（24 小时，缺失补 0；小时同样在 Python 里取，跨库兼容）──
    hourly_rows = db.session.query(Order.created_at).all()
    by_hour = {}
    for (created_at,) in hourly_rows:
        if not created_at:
            continue
        by_hour[created_at.hour] = by_hour.get(created_at.hour, 0) + 1
    hourly = [{"hour": h, "orders": by_hour.get(h, 0)} for h in range(24)]

    return ok({
        "days": days,
        "trend": trend,
        "category": category,
        "hourly": hourly,
        "top_items": _top_items(10),
    })
