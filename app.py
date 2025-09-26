import os
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash

# アプリケーションのインスタンスを作成
app = Flask(__name__)
app.config['SECRET_KEY'] = 'dev' # 開発用の仮のキーです。本番環境では複雑なものに変更してください。

# データベース設定
# プロジェクトのルートに 'instance' フォルダが作成され、その中に 'project.db' という名前でデータベースファイルが保存されます。
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'instance', 'project.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# データベースオブジェクトの作成
db = SQLAlchemy(app)

# Userモデルの定義
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)

    def __repr__(self):
        return f'<User {self.username}>'

# データベース初期化コマンド
@app.cli.command("init-db")
def init_db_command():
    """データベースを初期化します。"""
    # 'instance' フォルダが存在しない場合に作成
    instance_path = os.path.join(basedir, 'instance')
    if not os.path.exists(instance_path):
        os.makedirs(instance_path)
    db.create_all()
    print("Initialized the database.")

# アプリケーションのルートURLにアクセスした際のダミーのレスポンス
@app.route('/')
def index():
    return "Hello, World!"

# ユーザー登録ページ
@app.route('/register', methods=('GET', 'POST'))
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        error = None

        if not username:
            error = 'Username is required.'
        elif not password:
            error = 'Password is required.'
        elif User.query.filter_by(username=username).first() is not None:
            error = f"User {username} is already registered."

        if error is None:
            new_user = User(username=username, password=generate_password_hash(password))
            db.session.add(new_user)
            db.session.commit()
            flash('登録が完了しました。')
            return redirect(url_for('register'))

        flash(error)

    return render_template('register.html')


if __name__ == '__main__':
    # 'instance' フォルダが存在しない場合に作成
    if not os.path.exists(os.path.join(basedir, 'instance')):
        os.makedirs(os.path.join(basedir, 'instance'))
    app.run(debug=True)