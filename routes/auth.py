from flask import Blueprint, render_template, request, redirect, session, flash, url_for
from models.mongo_models import get_user_by_email, create_user
import bcrypt

auth_routes = Blueprint('auth', __name__)

@auth_routes.route('/auth/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email'].strip().lower()
        password = request.form['password']

        try:
            user = get_user_by_email(email)
            if user:
                stored_password = user.get('password')
                if isinstance(stored_password, str):
                    stored_password = stored_password.encode('utf-8')

                if stored_password and bcrypt.checkpw(password.encode('utf-8'), stored_password):
                    session['user'] = email
                    session['name'] = user['name']
                    session['role'] = user['role']
                    return redirect(url_for(f"{user['role']}.dashboard"))
        except Exception:
            flash('Login error occurred. Please try again.', 'danger')
            return render_template('login.html')

        flash('Invalid email or password', 'danger')
    return render_template('login.html')

@auth_routes.route('/auth/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name'].strip()
        email = request.form['email'].strip().lower()
        password = bcrypt.hashpw(request.form['password'].encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        role = request.form['role']

        try:
            existing = get_user_by_email(email)
            if existing:
                flash("Email already exists", 'warning')
            else:
                create_user(name, email, password, role)
                flash("Registration successful!", 'success')
                return redirect(url_for('auth.login'))
        except Exception:
            flash('Registration error occurred. Please try again.', 'danger')
    return render_template('register.html')

@auth_routes.route('/auth/logout')
def logout():
    session.clear()
    flash('You have been logged out successfully', 'info')
    return redirect(url_for('auth.login'))
