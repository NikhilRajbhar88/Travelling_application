from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

db = SQLAlchemy()

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    home_country = db.Column(db.String(100), default='India')
    currency = db.Column(db.String(10), default='INR')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    trips = db.relationship('Trip', backref='user', lazy=True, cascade='all, delete-orphan')
    saved_places = db.relationship('SavedPlace', backref='user', lazy=True, cascade='all, delete-orphan')

    def set_password(self, p): self.password_hash = generate_password_hash(p)
    def check_password(self, p): return check_password_hash(self.password_hash, p)

class Trip(db.Model):
    __tablename__ = 'trips'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    destination = db.Column(db.String(200), nullable=False)
    country = db.Column(db.String(100), nullable=False)
    duration_days = db.Column(db.Integer, nullable=False)
    budget = db.Column(db.Float, nullable=False)
    currency = db.Column(db.String(10), default='INR')
    travel_style = db.Column(db.String(50), default='budget')  # budget, moderate, comfort
    travelers = db.Column(db.Integer, default=1)
    start_date = db.Column(db.String(20), nullable=True)
    interests = db.Column(db.String(500), default='')
    ai_itinerary = db.Column(db.Text, nullable=True)
    ai_tips = db.Column(db.Text, nullable=True)
    notes = db.Column(db.Text, default='')
    status = db.Column(db.String(20), default='planning')  # planning, ongoing, completed
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    expenses = db.relationship('Expense', backref='trip', lazy=True, cascade='all, delete-orphan')

    @property
    def total_spent(self):
        return sum(e.amount for e in self.expenses)

    @property
    def budget_remaining(self):
        return self.budget - self.total_spent

    @property
    def budget_percent(self):
        if self.budget == 0: return 0
        return min(100, round((self.total_spent / self.budget) * 100))

class Expense(db.Model):
    __tablename__ = 'expenses'
    id = db.Column(db.Integer, primary_key=True)
    trip_id = db.Column(db.Integer, db.ForeignKey('trips.id'), nullable=False)
    category = db.Column(db.String(50), nullable=False)  # food, transport, stay, activities, misc
    description = db.Column(db.String(200), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    date = db.Column(db.String(20), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class SavedPlace(db.Model):
    __tablename__ = 'saved_places'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    place_name = db.Column(db.String(200), nullable=False)
    country = db.Column(db.String(100), nullable=False)
    notes = db.Column(db.Text, default='')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class ChatHistory(db.Model):
    __tablename__ = 'chat_history'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    message = db.Column(db.Text, nullable=False)
    response = db.Column(db.Text, nullable=False)
    topic = db.Column(db.String(100), default='general')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
