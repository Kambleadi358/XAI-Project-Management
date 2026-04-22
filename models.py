from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(120), nullable=False)
    role = db.Column(db.String(20), default='ProjectManager') # 'Admin' or 'ProjectManager'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Project(db.Model):
    __tablename__ = 'projects'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    domain = db.Column(db.String(50))
    project_size = db.Column(db.Float, nullable=False)
    team_size = db.Column(db.Integer, nullable=False)
    team_experience = db.Column(db.Float, nullable=False)
    requirement_clarity = db.Column(db.String(20))
    requirement_volatility = db.Column(db.Float)
    development_methodology = db.Column(db.String(20))
    schedule_constraint = db.Column(db.String(20))
    
    # Predictions
    predicted_effort = db.Column(db.Float)
    predicted_cost_usd = db.Column(db.Float)
    predicted_cost_inr = db.Column(db.Float)
    predicted_risk = db.Column(db.String(20))
    
    # Actual Values & Variance
    actual_cost = db.Column(db.Float, nullable=True)
    cost_variance = db.Column(db.Float, nullable=True)
    
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    user = db.relationship('User', backref=db.backref('projects', lazy=True))

class SystemLog(db.Model):
    __tablename__ = 'system_logs'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    action = db.Column(db.String(100), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    details = db.Column(db.Text)
    
    user = db.relationship('User', backref=db.backref('logs', lazy=True))
