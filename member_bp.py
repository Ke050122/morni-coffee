from flask import Blueprint, render_template, request, redirect, url_for
from flask.views import MethodView
from models import db, Member
from datetime import datetime

member_bp = Blueprint("member", __name__, url_prefix="/member")


# ──────────────────── 会员列表 ────────────────────
@member_bp.route("/list")
def member_list():
    page = int(request.args.get("page", 1))
    size = 15
    keyword = request.args.get("keyword", "")

    query = Member.query
    if keyword:
        query = query.filter(
            Member.name.like(f"%{keyword}%") |
            Member.phone.like(f"%{keyword}%")
        )

    total = query.count()
    skip = (page - 1) * size
    members = query.order_by(Member.join_date.desc()).offset(skip).limit(size).all()

    return render_template("member_list.html",
                           members=members, page=page,
                           size=size, total=total, keyword=keyword)


# ──────────────────── 新增会员 ────────────────────
@member_bp.route("/add", methods=["GET", "POST"])
def member_add():
    if request.method == "POST":
        birthday = None
        if request.form.get("birthday"):
            birthday = datetime.strptime(request.form.get("birthday"), "%Y-%m-%d").date()

        member = Member(
            name=request.form.get("name"),
            phone=request.form.get("phone"),
            gender=request.form.get("gender"),
            birthday=birthday,
            points=int(request.form.get("points", 0)),
            level=request.form.get("level", "普通会员"),
            notes=request.form.get("notes", ""),
        )
        db.session.add(member)
        db.session.commit()
        return redirect(url_for("member.member_list"))

    return render_template("member_add.html")


# ──────────────────── 编辑会员 ────────────────────
class MemberEditView(MethodView):
    def get(self, sid):
        m = Member.query.get(sid)
        return render_template("member_edit.html", m=m)

    def post(self, sid):
        m = Member.query.get(sid)
        m.name = request.form.get("name")
        m.phone = request.form.get("phone")
        m.gender = request.form.get("gender")
        m.birthday = datetime.strptime(request.form.get("birthday"), "%Y-%m-%d").date() \
            if request.form.get("birthday") else None
        m.points = int(request.form.get("points", 0))
        m.level = request.form.get("level", "普通会员")
        m.notes = request.form.get("notes", "")
        db.session.commit()
        return redirect(url_for("member.member_list"))


member_bp.add_url_rule("/edit/<int:sid>", view_func=MemberEditView.as_view("member_edit"))


# ──────────────────── 删除会员 ────────────────────
@member_bp.route("/delete/<int:sid>")
def member_delete(sid):
    m = Member.query.get(sid)
    db.session.delete(m)
    db.session.commit()
    return redirect(url_for("member.member_list"))
