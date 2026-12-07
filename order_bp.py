from flask import Blueprint, render_template, request, redirect, url_for
from models import db, Order, OrderItem, MenuItem, Category, CustomOption
from datetime import datetime
import random, string

order_bp = Blueprint("order", __name__)


def gen_order_no():
    now = datetime.now()
    seq = random.randint(1000, 9999)
    return f"NN{now.strftime('%y%m%d%H%M')}{seq}"


def parse_price(price_str):
    """从价格字符串中提取数字"""
    parts = price_str.replace("（", " ").replace("）", " ").split()
    for p in reversed(parts):
        try:
            return float(p)
        except:
            continue
    return 15.0


# ──────────────────── 1. 订单列表 ────────────────────
@order_bp.route("/list")
def order_list():
    page = int(request.args.get("page", 1))
    size = 15
    keyword = request.args.get("keyword", "")

    query = Order.query
    if keyword:
        query = query.filter(Order.order_no.like(f"%{keyword}%"))

    total = query.count()
    skip = (page - 1) * size
    orders = query.order_by(Order.created_at.desc()).offset(skip).limit(size).all()

    return render_template("order_list.html",
                           orders=orders, page=page,
                           size=size, total=total, keyword=keyword)


# ──────────────────── 2. 点单页面 ────────────────────
@order_bp.route("/add", methods=["GET", "POST"])
def order_add():
    if request.method == "POST":
        return submit_order()

    categories = Category.query.order_by(Category.sort_order).all()
    items_by_cat = {}
    for cat in categories:
        items = MenuItem.query.filter_by(category_id=cat.id, is_available=True).all()
        if items:
            items_by_cat[cat] = items

    options = CustomOption.query.order_by(CustomOption.sort_order).all()
    sweetness_opts = [o for o in options if o.option_type == "sweetness"]
    temp_opts = [o for o in options if o.option_type == "temp"]
    addon_opts = [o for o in options if o.option_type == "add_on"]

    return render_template("order_add.html",
                           items_by_cat=items_by_cat,
                           sweetness_opts=sweetness_opts,
                           temp_opts=temp_opts,
                           addon_opts=addon_opts)


def submit_order():
    """提交订单"""
    member_name = request.form.get("member_name", "散客").strip()
    if not member_name:
        member_name = "散客"
    payment = request.form.get("payment", "微信")
    note = request.form.get("note", "")

    item_ids = request.form.getlist("item_id[]")
    quantities = request.form.getlist("qty[]")
    sweetness_list = request.form.getlist("sweetness[]")
    temp_list = request.form.getlist("temp[]")
    addon_list = request.form.getlist("add_on[]")

    if not item_ids or not item_ids[0]:
        return redirect(url_for("order.order_add"))

    order = Order(
        order_no=gen_order_no(),
        member_name=member_name,
        payment=payment,
        note=note,
    )

    total = 0.0
    addon_prices = {o.label: o.price for o in CustomOption.query.filter_by(option_type="add_on").all()}

    for i, item_id in enumerate(item_ids):
        if not item_id:
            continue
        menu_item = MenuItem.query.get(int(item_id))
        if not menu_item:
            continue

        qty = int(quantities[i]) if i < len(quantities) and quantities[i] else 1
        unit_price = parse_price(menu_item.price)
        sweetness = sweetness_list[i] if i < len(sweetness_list) else ""
        temp = temp_list[i] if i < len(temp_list) else ""
        add_on = addon_list[i] if i < len(addon_list) else ""

        extra = addon_prices.get(add_on, 0)
        subtotal = (unit_price + extra) * qty
        total += subtotal

        oi = OrderItem(
            item_name=menu_item.name,
            quantity=qty,
            unit_price=unit_price,
            sweetness=sweetness,
            temperature=temp,
            add_ons=add_on,
            subtotal=round(subtotal, 2),
        )
        order.items.append(oi)

    order.total_price = round(total, 2)
    order.final_price = round(total, 2)
    db.session.add(order)
    db.session.commit()

    return redirect(url_for("order.order_detail", sid=order.id))


# ──────────────────── 3. 订单详情 ────────────────────
@order_bp.route("/detail/<int:sid>")
def order_detail(sid):
    order = Order.query.get(sid)
    return render_template("order_detail.html", order=order)


# ──────────────────── 4. 删除订单 ────────────────────
@order_bp.route("/delete/<int:sid>")
def order_delete(sid):
    order = Order.query.get(sid)
    db.session.delete(order)
    db.session.commit()
    return redirect(url_for("order.order_list"))
