from flask import Blueprint, render_template, redirect, url_for, flash, request, send_from_directory
from flask_login import login_user, logout_user, login_required, current_user
from app import db
from app.models import User
import os

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))
    return redirect(url_for('auth.login'))


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        remember = request.form.get('remember', False)

        user = User.query.filter_by(username=username).first()

        if user and user.check_password(password):
            if not user.is_approved and not user.is_admin:
                flash('Your account is pending admin approval.', 'warning')
                return render_template('auth/login.html')
            login_user(user, remember=bool(remember))
            next_page = request.args.get('next')
            return redirect(next_page or url_for('dashboard.index'))
        else:
            flash('Invalid username or password.', 'error')

    return render_template('auth/login.html')


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        confirm = request.form.get('confirm_password', '')

        if password != confirm:
            flash('Passwords do not match.', 'error')
            return render_template('auth/register.html')

        if User.query.filter_by(username=username).first():
            flash('Username already taken.', 'error')
            return render_template('auth/register.html')

        if User.query.filter_by(email=email).first():
            flash('Email already registered.', 'error')
            return render_template('auth/register.html')

        # First user gets admin + auto approved
        is_first = User.query.count() == 0
        user = User(
            username=username,
            email=email,
            is_admin=is_first,
            is_approved=is_first
        )
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        if is_first:
            flash('Admin account created! You can now log in.', 'success')
        else:
            flash('Account created! Waiting for admin approval.', 'success')

        return redirect(url_for('auth.login'))

    return render_template('auth/register.html')


@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logged out successfully.', 'success')
    return redirect(url_for('auth.login'))


@auth_bp.route('/terms-of-use/<path:filename>')
def terms_verification(filename):
    verification_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'static', 'verification')
    return send_from_directory(verification_dir, filename)


@auth_bp.route('/privacy-policy')
def privacy_policy():
    return render_template('privacy_policy.html')


@auth_bp.route('/terms-of-use')
def terms_of_use():
    return render_template('terms_of_use.html')


@auth_bp.route('/contact-us')
def contact_us():
    return render_template('contact_us.html')
