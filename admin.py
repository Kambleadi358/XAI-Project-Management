from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from models import db, User, SystemLog, Project
import os
import subprocess

admin_bp = Blueprint('admin', __name__)

def admin_required(f):
    def wrap(*args, **kwargs):
        if current_user.role != 'Admin':
            flash('Access restricted to Administrators.', 'danger')
            return redirect(url_for('project.dashboard'))
        return f(*args, **kwargs)
    wrap.__name__ = f.__name__
    return wrap

@admin_bp.route('/admin/dashboard')
@login_required
@admin_required
def dashboard():
    users = User.query.all()
    logs = SystemLog.query.order_by(SystemLog.timestamp.desc()).limit(10).all()
    return render_template('admin/dashboard.html', users=users, logs=logs)

@admin_bp.route('/admin/users/delete/<int:user_id>', methods=['POST'])
@login_required
@admin_required
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    if user.id == current_user.id:
        flash('Cannot delete yourself.', 'warning')
    else:
        db.session.delete(user)
        db.session.commit()
        flash('User deleted.', 'info')
    return redirect(url_for('admin.dashboard'))

@admin_bp.route('/admin/retrain', methods=['POST'])
@login_required
@admin_required
def retrain():
    # Academic retraining trigger
    try:
        python_path = os.path.join(os.getcwd(), '..', '.venv', 'Scripts', 'python.exe')
        subprocess.run([python_path, 'model_training.py'], check=True)
        
        log = SystemLog(user_id=current_user.id, action="Model Retraining", details="Admin triggered model retraining successfully.")
        db.session.add(log)
        db.session.commit()
        
        flash('Models retrained successfully!', 'success')
    except Exception as e:
        flash(f'Error retraining models: {str(e)}', 'danger')
        
    return redirect(url_for('admin.dashboard'))

@admin_bp.route('/admin/logs')
@login_required
@admin_required
def view_logs():
    logs = SystemLog.query.order_by(SystemLog.timestamp.desc()).all()
    return render_template('admin/logs.html', logs=logs)
