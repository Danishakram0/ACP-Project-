from extensions import db
from datetime import datetime
from flask_login import UserMixin

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), index=True, unique=True, nullable=False)
    email = db.Column(db.String(120), index=True, unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    monthly_budget = db.Column(db.Float, default=0.0) # Monthly fuel savings/budget
    vehicles = db.relationship('Vehicle', backref='owner', lazy=True)
    rides = db.relationship('Ride', backref='driver', lazy=True)
    fuel_logs = db.relationship('FuelLog', backref='user', lazy=True)

    def __repr__(self):
        return f'<User {self.username}>'

class Vehicle(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    make = db.Column(db.String(64), nullable=False)
    model = db.Column(db.String(64), nullable=False)
    year = db.Column(db.Integer, nullable=False)
    license_plate = db.Column(db.String(20), unique=True, nullable=False)
    fuel_type = db.Column(db.String(20)) # e.g., Petrol, Diesel, EV
    fuel_efficiency = db.Column(db.Float, default=8.0) # liters per 100km
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    rides = db.relationship('Ride', backref='vehicle', lazy=True)

class Ride(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    origin = db.Column(db.String(120), nullable=False)
    destination = db.Column(db.String(120), nullable=False)
    date_time = db.Column(db.DateTime, index=True, default=datetime.utcnow)
    available_seats = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(20), default='Scheduled') # Scheduled, Completed, Cancelled
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    vehicle_id = db.Column(db.Integer, db.ForeignKey('vehicle.id'), nullable=False)

class FuelLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.DateTime, index=True, default=datetime.utcnow)
    amount_liters = db.Column(db.Float, nullable=False)
    cost = db.Column(db.Float, nullable=False)
    odometer_reading = db.Column(db.Integer)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

# Need more tables based on requirements: ride_members, locations, payments
# These can be expanded later.
