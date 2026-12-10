import os
from dotenv import load_dotenv

load_dotenv()

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

from flask_wtf.csrf import CSRFProtect


db = SQLAlchemy()
DB_NAME = "database.db"

csrf = CSRFProtect()

def usd(value):
    """Format value as USD."""
    value = float(value)
    return "${:,.2f}".format(value)

def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = os.getenv('FLASK_SECRET_KEY')
    if not app.config['SECRET_KEY']:
        raise RuntimeError("FLASK_SECRET_KEY is missing from environment variables.")
    app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.getenv("FLASK_ENV") == "production"
    )
    csrf.init_app(app)
    database_url = os.getenv('DATABASE_URL')

    if database_url and database_url.startswith('postgres://'):
        database_url = database_url.replace(
        'postgres://',
        'postgresql://',
        1
    )
    app.config['SQLALCHEMY_DATABASE_URI'] = (
    database_url or f'sqlite:///{DB_NAME}'
    )
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    db.init_app(app)

    from .views import views
    from .auth import auth

    app.register_blueprint(views, url_prefix='/')
    app.register_blueprint(auth, url_prefix='/')

    from .models import User, Donation

    with app.app_context():
        db.create_all()

    login_manager = LoginManager()
    login_manager.login_view = 'auth.login'
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(id):
        return User.query.get(int(id))


    return app