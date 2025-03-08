from flask import render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required
import bcrypt
from models import db, User


def register_login_routes(app):
    @app.route('/login', methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            email = request.form['email']
            password = request.form['password']
            user = User.query.filter_by(email=email).first()
            if user:
                if bcrypt.checkpw(password.encode('utf-8'), user.password.encode('utf-8')):
                    login_user(user)
                    if user.role == 'admin':
                        flash("Admin login successful!", "success")
                        return redirect(url_for('admin_dashboard'))
                    else:
                        flash("Login successful!", "success")
                        return redirect(url_for('user_dashboard'))
                else:
                    flash("Incorrect password. Please try again.", "danger")
            else:
                flash("No user found with that email address.", "danger")
            return redirect(url_for('login'))
        return render_template('login.html')

    @app.route('/register', methods=["GET", "POST"])
    def register():
        if request.method == "POST":
                username = request.form.get('username')
                email = request.form.get('email')
                password = request.form.get('password')
                confirm_password = request.form.get('confirm_password')
                full_name = request.form.get('full_name')
                qualification = request.form.get('qualification')
                dob = request.form.get('dob')

                if not username or not email or not password or not confirm_password or not full_name:
                    flash("All required fields must be filled out.", "danger")
                    return render_template('register.html')

                if password != confirm_password:
                    flash("Passwords do not match.", "danger")
                    return render_template('register.html')

                existing_user = User.query.filter_by(username=username).first()
                existing_email = User.query.filter_by(email=email).first()
                if existing_user:
                    flash("Username already taken. Please choose a different one.", "danger")
                    return render_template('register.html')
                if existing_email:
                    flash("Email is already registered.", "danger")
                    return render_template('register.html')

                hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
                new_user = User(
                    username=username,
                    email=email,
                    password=hashed_password,
                    full_name=full_name,
                    qualification=qualification,
                    dob=dob
                )
                db.session.add(new_user)
                db.session.commit()
                flash("Registration successful, log in.", "success")
                return redirect(url_for('login'))
        return render_template('register.html')

    @app.route('/logout')
    @login_required
    def logout():
        logout_user()
        flash("You have been logged out.", "success")
        return redirect(url_for('login'))