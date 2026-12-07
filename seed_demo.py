"""猫腻咖啡馆演示数据种子脚本。

为数据看板铺一批可被图表识别的历史订单（默认近 30 天、按时段/分类加权）。
所有生成的订单号以 NN 开头且备注统一带 [DEMO]，可用 --clear 一键清除。
真实订单不受影响（重置只删带 [DEMO] 标记的）。

用法：
    python seed_demo.py            # 铺数据（默认 30 天）
    python seed_demo.py --days 14  # 仅近 14 天
    python seed_demo.py --clear    # 清除所有演示订单
"""
import argparse
import random
from datetime import datetime, timedelta

from api_app import app
from models import db, Category, MenuItem, CustomOption, Order, OrderItem
from api import parse_price, gen_order_no

DEMO_TAG = "[DEMO]"

# 时段权重：营业高峰在午后与晚间
HOUR_WEIGHTS = {
    8: 2, 9: 4, 10: 6, 11: 9, 12: 11, 13: 10,
    14: 12, 15: 13, 16: 11, 17: 9, 18: 10, 19: 12,
    20: 9, 21: 6, 22: 3,
}

# 分类热度权重（模拟真实偏好）
CATEGORY_WEIGHTS = {
    "鲜奶茶": 10, "奶盖": 7, "水果茶": 8, "气泡": 6,
    "美式": 5, "奶咖": 6, "微醺鸡尾": 2, "小食": 5,
}


def weighted_choice(weight_map, rng):
    items = list(weight_map.items())
    total = sum(w for _, w in items)
    r = rng.uniform(0, total)
    acc = 0.0
    for k, w in items:
        acc += w
        if r <= acc:
            return k
    return items[-1][0]


def pick_hour(rng):
    return weighted_choice(HOUR_WEIGHTS, rng)


def clear_demo():
    q = Order.query.filter(Order.note == DEMO_TAG)
    n = q.count()
    for o in q.all():
        db.session.delete(o)
    db.session.commit()
    print(f"已清除 {n} 条演示订单")


def seed(days=30, orders_per_day=(4, 9), seed_val=2026):
    rng = random.Random(seed_val)

    categories = {c.id: c.name for c in Category.query.all()}
    items = MenuItem.query.filter_by(is_available=True).all()
    if not items:
        print("没有在售菜品，先初始化菜单数据")
        return

    by_cat = {}
    for it in items:
        cat = categories.get(it.category_id, "其他")
        by_cat.setdefault(cat, []).append(it)

    addon_prices = {o.label: o.price for o in CustomOption.query.filter_by(option_type="add_on")}
    sweetness = [o.label for o in CustomOption.query.filter_by(option_type="sweetness")]
    temps = [o.label for o in CustomOption.query.filter_by(option_type="temp")]
    payments = ["微信"] * 6 + ["支付宝"] * 3 + ["现金"]

    today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    created = 0

    for offset in range(days):
        day = today - timedelta(days=offset)
        lo, hi = orders_per_day
        n_orders = rng.randint(lo, hi)
        # 周末略多
        if day.weekday() >= 5:
            n_orders = int(n_orders * 1.35)

        for _ in range(n_orders):
            hour = pick_hour(rng)
            minute = rng.randint(0, 59)
            ts = day.replace(hour=hour, minute=minute)
            if ts > datetime.now():
                continue

            order = Order(
                order_no=gen_order_no() + f"D{rng.randint(1000, 9999)}",
                member_name=rng.choice(["散客", "散客", "散客", "小王", "阿May", "李同学"]),
                payment=rng.choice(payments),
                note=DEMO_TAG,
                created_at=ts,
            )

            total = 0.0
            n_lines = rng.randint(1, 3)
            for _ in range(n_lines):
                cat = weighted_choice(CATEGORY_WEIGHTS, rng)
                pool = by_cat.get(cat) or items
                menu_item = rng.choice(pool)
                unit_price = parse_price(menu_item.price)
                add_on = rng.choice([""] * 4 + list(addon_prices.keys()))
                qty = rng.choices([1, 2, 3], weights=[7, 2, 1])[0]
                subtotal = (unit_price + addon_prices.get(add_on, 0)) * qty
                total += subtotal
                order.items.append(OrderItem(
                    item_name=menu_item.name,
                    quantity=qty,
                    unit_price=unit_price,
                    sweetness=rng.choice(sweetness + [""]),
                    temperature=rng.choice(temps + [""]),
                    add_ons=add_on,
                    subtotal=round(subtotal, 2),
                ))

            order.total_price = round(total, 2)
            order.final_price = round(total, 2)
            db.session.add(order)
            created += 1

    db.session.commit()
    print(f"已生成 {created} 条演示订单（近 {days} 天）")


def main():
    parser = argparse.ArgumentParser(description="猫腻演示数据种子")
    parser.add_argument("--days", type=int, default=30, help="铺多少天的历史数据")
    parser.add_argument("--clear", action="store_true", help="清除所有演示订单")
    args = parser.parse_args()

    with app.app_context():
        if args.clear:
            clear_demo()
            return
        # 先清掉旧的演示数据，避免重复叠加
        clear_demo()
        seed(days=args.days)


if __name__ == "__main__":
    main()
