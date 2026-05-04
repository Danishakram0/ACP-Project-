from flask import render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_user, current_user, logout_user, login_required
from extensions import db, bcrypt
from models import User, Vehicle, Ride, FuelLog
from datetime import datetime

def register_routes(app):
    @app.route('/')
    @app.route('/dashboard')
    @login_required
    def dashboard():
        # Calculate real metrics
        fuel_logs = FuelLog.query.filter_by(user_id=current_user.id).order_by(FuelLog.date.asc()).all()
        total_liters = sum(log.amount_liters for log in fuel_logs)
        total_cost = sum(log.cost for log in fuel_logs)
        
        # Calculate current month's cost
        current_month = datetime.utcnow().month
        current_year = datetime.utcnow().year
        current_month_logs = [log for log in fuel_logs if log.date.month == current_month and log.date.year == current_year]
        current_month_cost = sum(log.cost for log in current_month_logs)
        
        my_rides = Ride.query.filter_by(user_id=current_user.id).count()
        joined_rides = 0 # Future implementation

        # Chart Data
        chart_labels = [log.date.strftime('%b %d') for log in fuel_logs]
        chart_data = [log.amount_liters for log in fuel_logs]
        
        return render_template('dashboard.html', 
            total_liters=round(total_liters, 2), 
            total_cost=round(total_cost, 2),
            current_month_cost=round(current_month_cost, 2),
            budget=current_user.monthly_budget,
            my_rides=my_rides,
            chart_labels=chart_labels,
            chart_data=chart_data
        )

    @app.route('/login', methods=['GET', 'POST'])
    def login():
        if current_user.is_authenticated:
            return redirect(url_for('dashboard'))
        if request.method == 'POST':
            email = request.form.get('email')
            password = request.form.get('password')
            user = User.query.filter_by(email=email).first()
            if user and bcrypt.check_password_hash(user.password_hash, password):
                login_user(user)
                flash('Login successful!', 'success')
                next_page = request.args.get('next')
                return redirect(next_page) if next_page else redirect(url_for('dashboard'))
            else:
                flash('Login Unsuccessful. Please check email and password', 'danger')
        return render_template('login.html')

    @app.route('/register', methods=['GET', 'POST'])
    def register():
        if current_user.is_authenticated:
            return redirect(url_for('dashboard'))
        if request.method == 'POST':
            username = request.form.get('username')
            email = request.form.get('email')
            password = request.form.get('password')
            
            # Basic validation
            user_exists = User.query.filter_by(email=email).first()
            if user_exists:
                flash('Email already registered. Please log in.', 'danger')
                return redirect(url_for('register'))
            
            hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
            user = User(username=username, email=email, password_hash=hashed_password)
            db.session.add(user)
            db.session.commit()
            flash('Your account has been created! You are now able to log in', 'success')
            return redirect(url_for('login'))
        return render_template('register.html')

    @app.route('/logout')
    def logout():
        logout_user()
        return redirect(url_for('login'))

    @app.route('/profile', methods=['GET', 'POST'])
    @login_required
    def profile():
        if request.method == 'POST':
            budget = request.form.get('monthly_budget')
            if budget:
                current_user.monthly_budget = float(budget)
                db.session.commit()
                flash('Profile updated successfully!', 'success')
            return redirect(url_for('profile'))
        
        vehicles = Vehicle.query.filter_by(user_id=current_user.id).all()
        return render_template('profile.html', vehicles=vehicles)

    @app.route('/vehicle/add', methods=['POST'])
    @login_required
    def add_vehicle():
        make = request.form.get('make')
        model = request.form.get('model')
        year = request.form.get('year')
        license_plate = request.form.get('license_plate')
        fuel_type = request.form.get('fuel_type')
        fuel_efficiency = request.form.get('fuel_efficiency')
        
        new_vehicle = Vehicle(
            make=make,
            model=model,
            year=int(year),
            license_plate=license_plate,
            fuel_type=fuel_type,
            fuel_efficiency=float(fuel_efficiency) if fuel_efficiency else 8.0,
            user_id=current_user.id
        )
        db.session.add(new_vehicle)
        db.session.commit()
        flash('Vehicle added successfully!', 'success')
        return redirect(url_for('profile'))

    @app.route('/fuel', methods=['GET', 'POST'])
    @login_required
    def fuel():
        if request.method == 'POST':
            liters = request.form.get('liters')
            cost_str = request.form.get('cost')
            odometer = request.form.get('odometer')
            
            cost = float(cost_str)
            
            # Check budget
            if current_user.monthly_budget > 0:
                current_month = datetime.utcnow().month
                current_year = datetime.utcnow().year
                logs = FuelLog.query.filter_by(user_id=current_user.id).all()
                current_month_cost = sum(log.cost for log in logs if log.date.month == current_month and log.date.year == current_year)
                
                if current_month_cost + cost > current_user.monthly_budget:
                    flash(f'Warning: This fuel entry exceeds your monthly budget of ${current_user.monthly_budget}!', 'warning')
            
            new_log = FuelLog(
                amount_liters=float(liters),
                cost=cost,
                odometer_reading=int(odometer) if odometer else None,
                user_id=current_user.id
            )
            db.session.add(new_log)
            db.session.commit()
            flash('Fuel log added successfully!', 'success')
            return redirect(url_for('fuel'))
            
        logs = FuelLog.query.filter_by(user_id=current_user.id).order_by(FuelLog.date.desc()).all()
        return render_template('fuel.html', logs=logs)

    @app.route('/rides', methods=['GET', 'POST'])
    @login_required
    def rides():
        if request.method == 'POST':
            origin = request.form.get('origin')
            destination = request.form.get('destination')
            seats = request.form.get('seats')
            vehicle_id = request.form.get('vehicle_id')
            
            if not vehicle_id:
                flash('Please select a vehicle or add one in your profile.', 'danger')
                return redirect(url_for('rides'))

            new_ride = Ride(
                origin=origin,
                destination=destination,
                available_seats=int(seats),
                user_id=current_user.id,
                vehicle_id=int(vehicle_id)
            )
            db.session.add(new_ride)
            db.session.commit()
            flash('Carpool ride offered successfully!', 'success')
            return redirect(url_for('rides'))
            
        available_rides = Ride.query.filter(Ride.user_id != current_user.id).order_by(Ride.date_time.desc()).all()
        my_rides = Ride.query.filter_by(user_id=current_user.id).order_by(Ride.date_time.desc()).all()
        my_vehicles = Vehicle.query.filter_by(user_id=current_user.id).all()
        return render_template('rides.html', available_rides=available_rides, my_rides=my_rides, my_vehicles=my_vehicles)

    @app.route('/map')
    @login_required
    def map_view():
        vehicles = Vehicle.query.filter_by(user_id=current_user.id).all()
        return render_template('map.html', vehicles=vehicles)

    @app.route('/api/calculate_fuel')
    @login_required
    def api_calculate_fuel():
        from services.fuel import calculate_fuel_consumption
        from services.api import get_fuel_price
        
        distance = request.args.get('distance', type=float)
        vehicle_id = request.args.get('vehicle_id', type=int)
        
        if not distance:
            return jsonify({"error": "Distance required"}), 400
        
        if not vehicle_id:
            return jsonify({"error": "Vehicle required"}), 400
        
        # Get vehicle fuel efficiency
        vehicle = Vehicle.query.get(vehicle_id)
        if not vehicle or vehicle.user_id != current_user.id:
            return jsonify({"error": "Vehicle not found"}), 404
        
        fuel_efficiency = vehicle.fuel_efficiency
        
        # Calculate fuel consumption based on vehicle efficiency
        estimated_fuel = calculate_fuel_consumption(distance, fuel_efficiency)
        
        # Get fuel price
        price_info = get_fuel_price("Local")
        estimated_cost = estimated_fuel * price_info['price_per_liter']
        
        return jsonify({
            "distance_km": distance,
            "estimated_fuel_liters": estimated_fuel,
            "estimated_cost": estimated_cost,
            "currency": price_info['currency'],
            "vehicle_efficiency": fuel_efficiency
        })
