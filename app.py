from flask import Flask, render_template
from models import db, init_config
from menu_bp import menu_bp, init_menu_data
from user_bp import user_bp, init_admin
from order_bp import order_bp

app = Flask(__name__)
app.secret_key = "morni-cafe"

init_config(app)
db.init_app(app)

with app.app_context():
    db.create_all()
    init_menu_data()
    init_admin()

app.register_blueprint(menu_bp, url_prefix="/menu")
app.register_blueprint(user_bp, url_prefix="/user")
app.register_blueprint(order_bp, url_prefix="/order")

@app.route("/")
def index():
    return render_template("index.html")

if __name__ == '__main__':
    app.run(debug=True, port=5000)
