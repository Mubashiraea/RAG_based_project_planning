from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(100))
    email = db.Column(db.String(120), unique=True)

    password_hash = db.Column(db.String(255))  # NOT password

    role = db.Column(db.String(50))
    profile_image = db.Column(db.String(255), nullable=True)

    skills = db.Column(db.String(255))
    experience_years = db.Column(db.Integer, default=0)

    total_projects = db.Column(db.Integer, default=0)
    tasks_completed = db.Column(db.Integer, default=0)
    efficiency_score = db.Column(db.Float, default=0)
    current_workload = db.Column(db.Integer, default=0)

    # 🔐 SECURE PASSWORD METHODS
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)



class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200))
    required_skills = db.Column(db.String(200))
    complexity = db.Column(db.String(20))
    status = db.Column(db.String(50), default="Assigned")
    assigned_to = db.Column(db.Integer, db.ForeignKey("user.id"))



class Performance(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer)
    tasks_completed = db.Column(db.Integer, default=0)
    tasks_delayed = db.Column(db.Integer, default=0)
    efficiency_score = db.Column(db.Float, default=0.0)


class Notification(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer)
    message = db.Column(db.String(300))
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
class Module(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200))
    type = db.Column(db.String(50))
    description = db.Column(db.Text)
class ProjectModule(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    project_description = db.Column(db.Text, nullable=False)
    module_name = db.Column(db.String(200), nullable=False)
    assigned_to = db.Column(db.Integer, nullable=True)

    