import os
from flask import Flask, render_template, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, current_user
from flask_wtf.csrf import CSRFProtect
from models import db, User
from auth import auth_bp
from admin import admin_bp
from project import project_bp
from datetime import timedelta

def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'academic-xai-spm-secret-key-123'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///xai_spm.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(minutes=15)

    # Initialize extensions
    db.init_app(app)
    csrf = CSRFProtect(app)
    login_manager = LoginManager()
    login_manager.login_view = 'auth.login'
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(project_bp)

    @app.route('/')
    def root():
        if current_user.is_authenticated:
            if current_user.role == 'Admin':
                return redirect(url_for('admin.dashboard'))
            return redirect(url_for('project.dashboard'))
        return render_template('public_index.html')

    # Template Filters
    @app.template_filter('format_inr')
    def format_inr(value):
        s = str(int(value))
        if len(s) <= 3: return s
        last_three = s[-3:]
        others = s[:-3]
        res = ""
        for i in range(len(others) - 1, -1, -1):
            res = others[i] + res
            if (len(others) - i) % 2 == 0 and i != 0:
                res = "," + res
        return res + "," + last_three

    with app.app_context():
        db.create_all()
        # Create an admin user if it doesn't exist
        if not User.query.filter_by(username='admin').first():
            admin = User(username='admin', role='Admin')
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
            print("Admin user created: admin / admin123")

    return app

if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, port=5000)
