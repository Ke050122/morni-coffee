from flask import Blueprint, render_template, request, redirect, url_for
from flask.views import MethodView
from models import db, MenuItem, Category, CustomOption

menu_bp = Blueprint("menu", __name__)


@menu_bp.route("/list")
def menu_list():
    page = int(request.args.get("page", 1))
    size = 12
    keyword = request.args.get("keyword", "")
    cat_id = request.args.get("cat_id", "", type=str)

    query = MenuItem.query
    if keyword:
        query = query.filter(MenuItem.name.like(f"%{keyword}%"))
    if cat_id:
        query = query.filter(MenuItem.category_id == int(cat_id))

    total = query.count()
    skip = (page - 1) * size
    items = query.order_by(MenuItem.category_id).offset(skip).limit(size).all()
    categories = Category.query.order_by(Category.sort_order).all()

    return render_template("menu_list.html",
                           items=items, page=page, size=size, total=total,
                           keyword=keyword, cat_id=cat_id, categories=categories)


@menu_bp.route("/add", methods=["GET", "POST"])
def menu_add():
    categories = Category.query.order_by(Category.sort_order).all()

    if request.method == "POST":
        cat = Category.query.get(int(request.form.get("category_id")))
        item = MenuItem(
            name=request.form.get("name"),
            category_id=cat.id,
            price=request.form.get("price"),
            description=request.form.get("description", ""),
            is_featured=request.form.get("is_featured") == "on",
        )
        db.session.add(item)
        db.session.commit()
        return redirect(url_for("menu.menu_list"))

    return render_template("menu_add.html", categories=categories)


class MenuEditView(MethodView):
    def get(self, sid):
        item = MenuItem.query.get(sid)
        categories = Category.query.order_by(Category.sort_order).all()
        return render_template("menu_edit.html", item=item, categories=categories)

    def post(self, sid):
        item = MenuItem.query.get(sid)
        cat = Category.query.get(int(request.form.get("category_id")))
        item.name = request.form.get("name")
        item.category_id = cat.id
        item.price = request.form.get("price")
        item.description = request.form.get("description", "")
        item.is_featured = request.form.get("is_featured") == "on"
        item.is_available = request.form.get("is_available") == "on"
        db.session.commit()
        return redirect(url_for("menu.menu_list"))


menu_bp.add_url_rule("/edit/<int:sid>", view_func=MenuEditView.as_view("menu_edit"))


@menu_bp.route("/delete/<int:sid>")
def menu_delete(sid):
    db.session.delete(MenuItem.query.get(sid))
    db.session.commit()
    return redirect(url_for("menu.menu_list"))


def init_menu_data():
    if Category.query.count() > 0:
        return

    cats = [
        Category(name="鲜奶茶", icon="🧋", sort_order=1),
        Category(name="奶盖", icon="🧀", sort_order=2),
        Category(name="水果茶", icon="🍹", sort_order=3),
        Category(name="气泡", icon="🫧", sort_order=4),
        Category(name="美式", icon="☕", sort_order=5),
        Category(name="奶咖", icon="🥛", sort_order=6),
        Category(name="微醺鸡尾", icon="🍸", sort_order=7),
        Category(name="小食", icon="🍟", sort_order=8),
    ]
    db.session.add_all(cats)
    db.session.commit()

    cat_map = {c.name: c.id for c in Category.query.all()}

    items_data = [
        ("枫伴青（冰/热）", "鲜奶茶", "M 15 / L 18"),
        ("月栖玉桂（冰/热）", "鲜奶茶", "M 15 / L 18"),
        ("招牌云顶奶茶（冰/热）", "鲜奶茶", "M 15 / L 18"),
        ("金桂丸子鲜乳茶（冰/热）", "鲜奶茶", "M 18 / L 21"),
        ("一抹绿（冰）", "鲜奶茶", "M 12 / L 15"),
        ("青稞烤奶（冰/热）", "鲜奶茶", "M 12 / L 15"),
        ("莫吉托奶绿（冰/热）", "鲜奶茶", "M 10 / L 13"),
        ("巧克力奶茶（冰/热）", "鲜奶茶", "M 12 / L 15"),
        ("冰菊普洱茶（冰/热）", "鲜奶茶", "M 12 / L 15"),
        ("桂花乌龙茶（冰/热）", "鲜奶茶", "M 12 / L 15"),
        ("茉莉绿茶（冰/热）", "鲜奶茶", "M 12 / L 15"),
        ("经典红茶（冰/热）", "鲜奶茶", "M 12 / L 15"),
        ("白桃乌龙奶盖（冰/热）", "奶盖", "M 15 / L 18"),
        ("抹茶奶盖（冰/热）", "奶盖", "M 12 / L 15"),
        ("可可奶盖（冰/热）", "奶盖", "M 12 / L 15"),
        ("圣托里尼（冰/热）", "奶盖", "M 15 / L 18"),
        ("满杯芒芒（700ml）", "水果茶", "20"),
        ("西树杨枝甘露（700ml）", "水果茶", "22"),
        ("霸气牛油果（500ml）", "水果茶", "22"),
        ("浮云椰子水（700ml）", "水果茶", "20"),
        ("潮汕黄皮饮（700ml）", "水果茶", "18"),
        ("香柠芭乐（700ml）", "水果茶", "18"),
        ("生打椰椰（700ml）", "水果茶", "18"),
        ("柚柠茶", "水果茶", "M 12 / L 15"),
        ("石榴柠檬茶（700ml）", "水果茶", "18"),
        ("苦瓜柠檬茶（700ml）", "水果茶", "18"),
        ("玫瑰柠檬茶（700ml）", "水果茶", "18"),
        ("海妖（芦荟+泰国蓝椰花+柠檬汁）", "气泡", "M 15 / L 18"),
        ("夏之夜（蓝柑橘+白兰地酒）", "气泡", "M 12 / L 15"),
        ("吸血鬼（石榴汁）", "气泡", "M 12 / L 15"),
        ("蓝柑可尔必思", "气泡", "M 15 / L 18"),
        ("柠檬可尔必思", "气泡", "M 15 / L 18"),
        ("青柠冰菊莫吉托", "气泡", "M 15 / L 18"),
        ("柠檬莫吉托（可做含酒版）", "气泡", "(冰500ml) 18"),
        ("星云力娇（蜜桃酒+金酒）", "气泡", "(冰500ml) 22"),
        ("肉桂接骨木气泡", "气泡", "(冰700ml) 20"),
        ("玫瑰爆珠气泡", "气泡", "(冰700ml) 20"),
        ("幻彩石榴气泡", "气泡", "(冰700ml) 20"),
        ("冰美式（无奶无糖）", "美式", "550ml 12 / 700ml 17"),
        ("热美式（无奶无糖）", "美式", "300ml 12 / 500ml 17"),
        ("香柠冰美式（500ml）", "美式", "18"),
        ("橙汁冰美式（500ml）", "美式", "18"),
        ("椰青冰美式（500ml）", "美式", "18"),
        ("话梅冰美式（500ml）", "美式", "20"),
        ("卡布（冰350ml / 热350ml）", "奶咖", "15"),
        ("无糖拿铁（冰350ml / 热350ml）", "奶咖", "15"),
        ("椰乳拿铁（冰350ml / 热350ml）", "奶咖", "22"),
        ("焦糖拿铁（冰350ml / 热350ml）", "奶咖", "18"),
        ("巧克力拿铁（冰350ml / 热350ml）", "奶咖", "18"),
        ("栀子花拿铁（冰500ml / 热350ml）", "奶咖", "20"),
        ("黄香蕉拿铁（冰500ml / 热350ml）", "奶咖", "20"),
        ("山茶花拿铁（冰500ml / 热350ml）", "奶咖", "20"),
        ("自由古巴", "微醺鸡尾", "28"),
        ("龙舌兰日出", "微醺鸡尾", "28"),
        ("长岛冰茶", "微醺鸡尾", "35"),
        ("tomorrow", "微醺鸡尾", "38"),
        ("黄金掌中宝（150g）", "小食", "15"),
        ("烟熏手枪腿", "小食", "15"),
        ("小酥肉（150g）", "小食", "12"),
        ("章鱼丸（8个）", "小食", "15"),
        ("切段烤肠（12个）", "小食", "12"),
        ("奥尔良烤翅", "小食", "28"),
        ("麻麻鸡翘尖（15个）", "小食", "15"),
        ("爆汁鸡腿卷", "小食", "8"),
        ("脆皮年糕", "小食", "12"),
        ("薯条", "小食", "小份 10 / 大份 18"),
        ("龙虾饼（4个）", "小食", "12"),
        ("鸡米花（150g）", "小食", "12"),
        ("香草冰淇淋", "小食", "12"),
        ("皇家丝滑巧克力", "小食", "18"),
        ("巴斯克（阿芝士蛋糕）", "小食", "20"),
    ]

    items = []
    for name, cat_name, price in items_data:
        items.append(MenuItem(name=name, category_id=cat_map[cat_name], price=price))
    db.session.add_all(items)

    options = []
    for opt in [
        ("sweetness", "无糖 0%", 0, 1), ("sweetness", "微糖 25%", 0, 2),
        ("sweetness", "半糖 50%", 0, 3), ("sweetness", "少糖 75%", 0, 4),
        ("sweetness", "多糖 120%", 0, 5),
        ("temp", "多冰", 0, 1), ("temp", "少冰", 0, 2),
        ("temp", "常温", 0, 3), ("temp", "温", 0, 4), ("temp", "热", 0, 5),
        ("add_on", "蓝水晶", 2, 1), ("add_on", "水晶冻", 2, 2),
        ("add_on", "椰果", 2, 3), ("add_on", "燕麦", 2, 4),
        ("add_on", "脆波波", 3, 5), ("add_on", "丸子", 3, 6),
        ("add_on", "爆爆蛋", 3, 7), ("add_on", "黑糖水晶", 3, 8),
        ("add_on", "白朗姆酒30ml", 5, 9), ("add_on", "浓缩咖啡30ml", 5, 10),
    ]:
        options.append(CustomOption(option_type=opt[0], label=opt[1], price=opt[2], sort_order=opt[3]))
    db.session.add_all(options)
    db.session.commit()
    print("--- 初始数据就绪")
