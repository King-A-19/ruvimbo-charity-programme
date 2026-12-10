from flask import Blueprint, render_template, request, flash, redirect, url_for
from .models import User
from werkzeug.security import generate_password_hash, check_password_hash
from .import db
from flask_login import login_user, login_required, logout_user, current_user

auth = Blueprint('auth', __name__)


@auth.route('/login', methods=['GET', 'POST'])
def login():

    if current_user.is_authenticated:
        return redirect(url_for('views.home'))

    if request.method == 'POST':

        email = (request.form.get('email') or '').strip().lower()
        password = request.form.get('password') or ''

        if not email or not password:
            flash('Please enter both email and password.', category='error')

        else:
            user = User.query.filter_by(email=email).first()

            if user and check_password_hash(user.password, password):
                login_user(user, remember=True)

                flash('Logged in successfully!', category='success')

                return redirect(url_for('views.home'))

            else:
                flash('Invalid email or password. Please try again.', category='error')

    return render_template('login.html', user=current_user)


@auth.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('auth.login'))


@auth.route('/sign-up', methods=['GET', 'POST'])
def sign_up():

    if current_user.is_authenticated:
        return redirect(url_for('views.home'))

    if request.method == 'POST':

        email = (request.form.get('email') or '').strip().lower()
        first_name = (request.form.get('firstName') or '').strip()
        password1 = request.form.get('password1') or ''
        password2 = request.form.get('password2') or ''

        if not email or not first_name or not password1 or not password2:
            flash('Please complete all fields.', category='error')

        elif '@' not in email or '.' not in email.split('@')[-1]:
            flash('Please enter a valid email address.', category='error')

        elif User.query.filter_by(email=email).first():
            flash('An account with this email already exists.', category='error')

        elif len(first_name) < 2:
            flash('First name must contain at least 2 characters.', category='error')

        elif password1 != password2:
            flash('Passwords do not match.', category='error')

        elif len(password1) < 8:
            flash('Password must be at least 8 characters.', category='error')

        else:
            new_user = User(
                email=email,
                first_name=first_name,
                password=generate_password_hash(
                    password1,
                    method='pbkdf2:sha256'
                )
            )

            db.session.add(new_user)
            db.session.commit()

            login_user(new_user, remember=True)

            flash('Your account has been created successfully!', category='success')

            return redirect(url_for('views.home'))

    return render_template('sign_up.html', user=current_user)
