from flask import Blueprint, render_template, redirect, url_for, request, flash, session
from flask_login import login_user, logout_user, login_required, current_user
from models import db, User, SystemLog
from datetime import timedelta

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        role = request.form.get('role', 'ProjectManager')

        user_exists = User.query.filter_by(username=username).first()
        if user_exists:
            flash('Username already exists.', 'danger')
            return redirect(url_for('auth.register'))

        new_user = User(username=username, role=role)
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()

        # Log Registration
        log = SystemLog(user_id=new_user.id, action="User Registration", details=f"User {username} registered as {role}")
        db.session.add(log)
        db.session.commit()

        flash('Registration successful. Please login.', 'success')
        return redirect(url_for('auth.login'))

    return render_template('register.html')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        remember = True if request.form.get('remember') else False

        user = User.query.filter_by(username=username).first()

        if not user or not user.check_password(password):
            # Log Failed Login Attempt
            log = SystemLog(action="Login Failed", details=f"Failed login attempt for username: {username}")
            db.session.add(log)
            db.session.commit()
            
            flash('Invalid username or password.', 'danger')
            return redirect(url_for('auth.login'))

        login_user(user, remember=remember)
        session.permanent = True
        
        # Log Successful Login
        log = SystemLog(user_id=user.id, action="Login Successful", details=f"User {username} logged in.")
        db.session.add(log)
        db.session.commit()

        if user.role == 'Admin':
            return redirect(url_for('admin.dashboard'))
        return redirect(url_for('project.dashboard'))

    return render_template('login.html')

@auth_bp.route('/logout')
@login_required
def logout():
    log = SystemLog(user_id=current_user.id, action="Logout", details=f"User {current_user.username} logged out.")
    db.session.add(log)
    db.session.commit()
    logout_user()
    return redirect(url_for('auth.login'))
