import os
import sqlite3
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_login import LoginManager
from flask_migrate import Migrate
from flask_ckeditor import CKEditor

app = Flask(__name__)

app.config[
    "SECRET_KEY"
] = "62913a7dac3933f87a84626fcdeaaf9e2653f0a000843efd9bf2b31ba4767402"

database_url = os.environ.get("DATABASE_URL")
if database_url and database_url.startswith("postgres://"):
    database_url = database_url.replace("postgres://", "postgresql://", 1)

app.config["SQLALCHEMY_DATABASE_URI"] = database_url or "sqlite:///pythonic.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = True
app.config['CKEDITOR_ENABLE_CODESNIPPET'] = True
app.config['CKEDITOR_FILE_UPLOADER'] = 'upload'

db = SQLAlchemy(app)
bcrypt = Bcrypt(app)
migrate = Migrate(app, db)
login_manager = LoginManager(app)
login_manager.login_view = "login"
login_manager.login_message_category = "info"

ckeditor = CKEditor(app)

from pythonic import routes
from pythonic.models import Test

with app.app_context():
    db.create_all()

    if Test.query.count() == 0:
        possible_paths = [
            os.path.join(app.instance_path, 'pythonic.db'),
            os.path.join(app.root_path, 'pythonic.db'),
            'pythonic.db'
        ]
        for db_path in possible_paths:
            if os.path.exists(db_path):
                conn = sqlite3.connect(db_path)
                cursor = conn.cursor()
                cursor.execute("SELECT name, description, low, high FROM test")
                for row in cursor.fetchall():
                    new_test = Test(name=row[0], description=row[1], low=row[2], high=row[3])
                    db.session.add(new_test)
                db.session.commit()
                conn.close()
                break
