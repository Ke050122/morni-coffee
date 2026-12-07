from flask import Blueprint, request, jsonify
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

from models import db, User


user_bp = Blueprint("user", __name__)


@user_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True)
    if data is None:
        return jsonify({"code": 400, "message": "请求格式错误"})

    username = data.get("username", "").strip()
    password = data.get("password", "").strip()

    if not username or not password:
        return jsonify({"code": 400, "message": "账号和密码不能为空"})

    user = User.query.filter_by(username=username).first()
    if user is None or not check_password_hash(user.password, password):
        return jsonify({"code": 401, "message": "账号或密码错误"})

    return jsonify({"code": 200, "message": "登录成功"})


def init_admin():
    if User.query.count() == 0:
        admin_user = User(
            username="admin",
            password=generate_password_hash("123456"),
            real_name="管理员"
        )
        db.session.add(admin_user)
        db.session.commit()
        print("--- 已创建默认管理员账号（用户名: admin, 密码: 123456）")
