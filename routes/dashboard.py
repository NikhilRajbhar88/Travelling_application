from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from models import db, Trip, Expense, SavedPlace, ChatHistory
from ai_helper import generate_itinerary, generate_packing_list, generate_budget_tips, chat_with_ai

dashboard_bp = Blueprint('dashboard', __name__, url_prefix='/app')

CURRENCIES = ['INR', 'USD', 'EUR', 'GBP', 'AED', 'SGD', 'THB', 'JPY', 'AUD', 'CAD']
CATEGORIES = ['🍜 Food', '🚌 Transport', '🏨 Stay', '🎭 Activities', '🛍️ Shopping', '💊 Health', '📦 Misc']

@dashboard_bp.route('/')
@login_required
def home():
    trips = Trip.query.filter_by(user_id=current_user.id).order_by(Trip.created_at.desc()).all()
    saved = SavedPlace.query.filter_by(user_id=current_user.id).all()
    total_trips = len(trips)
    countries = len(set(t.country for t in trips))
    total_saved = sum(t.total_spent for t in trips)
    return render_template('dashboard/home.html', trips=trips, saved=saved,
                           total_trips=total_trips, countries=countries, total_saved=total_saved)

# ===== TRIPS =====
@dashboard_bp.route('/trips/new', methods=['GET', 'POST'])
@login_required
def new_trip():
    if request.method == 'POST':
        destination = request.form.get('destination', '').strip()
        country = request.form.get('country', '').strip()
        duration_days = int(request.form.get('duration_days', 3))
        budget = float(request.form.get('budget', 0))
        currency = request.form.get('currency', current_user.currency)
        travel_style = request.form.get('travel_style', 'budget')
        travelers = int(request.form.get('travelers', 1))
        start_date = request.form.get('start_date', '')
        interests = request.form.get('interests', '')
        if not destination or not country or not budget:
            flash('Destination, country and budget are required.', 'error')
            return render_template('dashboard/new_trip.html', currencies=CURRENCIES)
        trip = Trip(user_id=current_user.id, destination=destination, country=country,
                    duration_days=duration_days, budget=budget, currency=currency,
                    travel_style=travel_style, travelers=travelers,
                    start_date=start_date, interests=interests)
        db.session.add(trip)
        db.session.commit()
        flash(f'Trip to {destination} created! 🌍', 'success')
        return redirect(url_for('dashboard.trip_detail', trip_id=trip.id))
    return render_template('dashboard/new_trip.html', currencies=CURRENCIES)

@dashboard_bp.route('/trips/<int:trip_id>')
@login_required
def trip_detail(trip_id):
    trip = Trip.query.filter_by(id=trip_id, user_id=current_user.id).first_or_404()
    expenses_by_cat = {}
    for e in trip.expenses:
        cat = e.category
        expenses_by_cat[cat] = expenses_by_cat.get(cat, 0) + e.amount
    return render_template('dashboard/trip_detail.html', trip=trip,
                           categories=CATEGORIES, expenses_by_cat=expenses_by_cat)

@dashboard_bp.route('/trips/<int:trip_id>/delete', methods=['POST'])
@login_required
def delete_trip(trip_id):
    trip = Trip.query.filter_by(id=trip_id, user_id=current_user.id).first_or_404()
    db.session.delete(trip)
    db.session.commit()
    flash('Trip deleted.', 'success')
    return redirect(url_for('dashboard.home'))

@dashboard_bp.route('/trips/<int:trip_id>/status', methods=['POST'])
@login_required
def update_trip_status(trip_id):
    trip = Trip.query.filter_by(id=trip_id, user_id=current_user.id).first_or_404()
    trip.status = request.form.get('status', trip.status)
    db.session.commit()
    return redirect(url_for('dashboard.trip_detail', trip_id=trip.id))

# ===== EXPENSES =====
@dashboard_bp.route('/trips/<int:trip_id>/expense/add', methods=['POST'])
@login_required
def add_expense(trip_id):
    trip = Trip.query.filter_by(id=trip_id, user_id=current_user.id).first_or_404()
    category = request.form.get('category', 'Misc')
    description = request.form.get('description', '').strip()
    amount = float(request.form.get('amount', 0))
    date = request.form.get('date', '')
    if not description or amount <= 0:
        flash('Description and amount are required.', 'error')
    else:
        expense = Expense(trip_id=trip.id, category=category,
                         description=description, amount=amount, date=date)
        db.session.add(expense)
        db.session.commit()
        flash('Expense added!', 'success')
    return redirect(url_for('dashboard.trip_detail', trip_id=trip.id))

@dashboard_bp.route('/expense/<int:expense_id>/delete', methods=['POST'])
@login_required
def delete_expense(expense_id):
    expense = Expense.query.get_or_404(expense_id)
    trip = Trip.query.filter_by(id=expense.trip_id, user_id=current_user.id).first_or_404()
    db.session.delete(expense)
    db.session.commit()
    flash('Expense removed.', 'success')
    return redirect(url_for('dashboard.trip_detail', trip_id=trip.id))

# ===== AI FEATURES =====
@dashboard_bp.route('/trips/<int:trip_id>/generate-itinerary', methods=['POST'])
@login_required
def gen_itinerary(trip_id):
    trip = Trip.query.filter_by(id=trip_id, user_id=current_user.id).first_or_404()
    try:
        result = generate_itinerary(trip.destination, trip.country, trip.duration_days,
                                    trip.budget, trip.currency, trip.travel_style,
                                    trip.travelers, trip.interests)
        trip.ai_itinerary = result
        db.session.commit()
        return jsonify({'success': True, 'content': result})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@dashboard_bp.route('/trips/<int:trip_id>/packing-list', methods=['POST'])
@login_required
def gen_packing(trip_id):
    trip = Trip.query.filter_by(id=trip_id, user_id=current_user.id).first_or_404()
    month = request.json.get('month', 'January')
    try:
        result = generate_packing_list(trip.destination, trip.country, trip.duration_days, month)
        return jsonify({'success': True, 'content': result})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@dashboard_bp.route('/trips/<int:trip_id>/budget-tips', methods=['POST'])
@login_required
def gen_budget_tips(trip_id):
    trip = Trip.query.filter_by(id=trip_id, user_id=current_user.id).first_or_404()
    try:
        result = generate_budget_tips(trip.destination, trip.country, trip.budget,
                                      trip.currency, trip.travelers)
        trip.ai_tips = result
        db.session.commit()
        return jsonify({'success': True, 'content': result})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ===== AI CHAT =====
@dashboard_bp.route('/chat')
@login_required
def chat():
    history = ChatHistory.query.filter_by(user_id=current_user.id)\
        .order_by(ChatHistory.created_at.desc()).limit(30).all()
    trips = Trip.query.filter_by(user_id=current_user.id).all()
    return render_template('dashboard/chat.html', history=reversed(list(history)), trips=trips)

@dashboard_bp.route('/chat/send', methods=['POST'])
@login_required
def chat_send():
    data = request.get_json()
    message = data.get('message', '').strip()
    destination = data.get('destination', '')
    budget = data.get('budget', '')
    currency = data.get('currency', current_user.currency)
    if not message:
        return jsonify({'error': 'Message is empty'}), 400
    try:
        response = chat_with_ai(message, destination, budget, currency)
        record = ChatHistory(user_id=current_user.id, message=message,
                             response=response, topic=destination or 'general')
        db.session.add(record)
        db.session.commit()
        return jsonify({'response': response})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ===== EXPLORE =====
@dashboard_bp.route('/explore')
@login_required
def explore():
    return render_template('dashboard/explore.html')

@dashboard_bp.route('/explore/destination', methods=['POST'])
@login_required
def explore_destination():
    data = request.get_json()
    destination = data.get('destination', '').strip()
    budget = data.get('budget', '')
    currency = data.get('currency', current_user.currency)
    travelers = data.get('travelers', 1)
    if not destination:
        return jsonify({'error': 'Please enter a destination'}), 400
    try:
        result = generate_budget_tips(destination, '', budget, currency, travelers)
        return jsonify({'success': True, 'content': result})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ===== SAVED PLACES =====
@dashboard_bp.route('/saved/add', methods=['POST'])
@login_required
def save_place():
    place_name = request.form.get('place_name', '').strip()
    country = request.form.get('country', '').strip()
    notes = request.form.get('notes', '').strip()
    if place_name and country:
        db.session.add(SavedPlace(user_id=current_user.id, place_name=place_name,
                                  country=country, notes=notes))
        db.session.commit()
        flash(f'{place_name} saved to your wishlist! 💫', 'success')
    return redirect(url_for('dashboard.home'))

@dashboard_bp.route('/saved/<int:place_id>/delete', methods=['POST'])
@login_required
def delete_saved(place_id):
    place = SavedPlace.query.filter_by(id=place_id, user_id=current_user.id).first_or_404()
    db.session.delete(place)
    db.session.commit()
    return redirect(url_for('dashboard.home'))
