from flask import render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required
import bcrypt
from models import db, User
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, DateField
from wtforms.validators import DataRequired, EqualTo, Optional

class logger(FlaskForm):
    email = StringField("Enter Your Email", validators=[DataRequired()])
    password = PasswordField("Password", validators=[DataRequired()])
    submit = SubmitField("submit")

class registrationForm(FlaskForm):
    username = StringField("Enter Your username", validators=[DataRequired()])
    full_name = StringField("Enter Your full name", validators=[DataRequired()])
    email = StringField("Enter Your Email", validators=[DataRequired()])
    password = PasswordField("Password", validators=[DataRequired()])
    confirm_password = PasswordField("Enter the password again", validators=[DataRequired(), EqualTo('password', message="Passwords must match.")])
    qualification = StringField("Qualification", validators=[Optional()])
    dob= DateField("Date of Birth", format='%Y-%m-%d', validators=[Optional()])
    submit = SubmitField("submit")

def register_login_routes(app):
    @app.route('/login', methods=["GET", "POST"])
    def login():
        form = logger()
        if form.validate_on_submit():
            email = form.email.data
            password = form.password.data
            user = User.query.filter_by(email=email).first()
            if user:
                if bcrypt.checkpw(password.encode('utf-8'), user.password.encode('utf-8')):
                    login_user(user)
                    if user.role == 'admin':
                        flash("Admin login successful")
                        return redirect(url_for('admin_dashboard'))
                    else:
                        flash("Login successful")
                        return redirect(url_for('user_dashboard'))
                else:
                    flash("Incorrect credentials try again.")
            else:
                flash("No user found with that email address.")
            return redirect(url_for('login'))
        return render_template('login.html', form=form)

    @app.route('/register', methods=["GET", "POST"])
    def register():
        form = registrationForm()
        if form.validate_on_submit():
            username = form.username.data
            email = form.email.data
            password = form.password.data
            confirm_password = form.confirm_password.data
            full_name = form.full_name.data
            qualification = form.qualification.data
            dob = form.dob.data
            existing_user = User.query.filter_by(username=username).first()
            existing_email = User.query.filter_by(email=email).first()
            if existing_user:
                flash("Username already taken. Please choose a different one.")
                return render_template('register.html', form=form)
            if existing_email:
                flash("Email is already registered.")
                return render_template('register.html', form=form)
            hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode()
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
            flash("Registration successful. Please log in.")
            return redirect(url_for('login'))
        return render_template('register.html', form=form)

    @app.route('/logout')
    @login_required
    def logout():
        logout_user()
        flash("You have been logged out.")
        return redirect(url_for('login'))