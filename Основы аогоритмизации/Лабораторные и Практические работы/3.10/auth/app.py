import os
import secrets
from datetime import datetime, timedelta, timezone
from pathlib import Path
from flask import Flask, render_template, redirect, url_for, session
from flask_session import Session
from flask_sqlalchemy import SQLAlchemy
from flask_wtf import FlaskForm, CSRFProtect
from werkzeug.security import generate_password_hash, check_password_hash
from wtforms import StringField, PasswordField
from wtforms.validators import DataRequired, Length, Email
from sqlalchemy.exc import IntegrityError

app = Flask(__name__)
root = Path(__file__).resolve().parent
app.config.update(
    SECRET_KEY=os.getenv('SECRET_KEY') or secrets.token_hex(32),
    SQLALCHEMY_DATABASE_URI='sqlite:///' + (root / 'sessions.db').as_posix(),
    SQLALCHEMY_BINDS={'users': 'sqlite:///' + (root / 'users.db').as_posix()},
    SQLALCHEMY_TRACK_MODIFICATIONS=False, SESSION_TYPE='sqlalchemy',
    SESSION_PERMANENT=True, PERMANENT_SESSION_LIFETIME=timedelta(days=7),
    SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE='Lax')
db = SQLAlchemy(app)
app.config['SESSION_SQLALCHEMY'] = db
Session(app)
CSRFProtect(app)


class User(db.Model):
    __bind_key__ = 'users'
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    email = db.Column(db.String(254), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))


with app.app_context():
    db.create_all()


required = DataRequired(message='Заполните поле.')


class LoginForm(FlaskForm):
    username = StringField('Имя пользователя', filters=[lambda v: (v or '').strip()],
                           validators=[required, Length(max=64, message='Не более 64 символов.')])
    password = PasswordField('Пароль', validators=[required])


class RegisterForm(LoginForm):
    email = StringField('Электронная почта', filters=[lambda v: (v or '').strip().lower()],
                        validators=[required, Email(message='Проверьте адрес почты.'),
                                    Length(max=254, message='Не более 254 символов.')])


def enter(user):
    session.clear()
    session['user_id'] = user.id
    app.session_interface.regenerate(session)
    return redirect(url_for('profile'))


@app.route('/register', methods=['GET', 'POST'])
def register():
    if session.get('user_id'):
        return redirect(url_for('profile'))
    form = RegisterForm()
    if form.validate_on_submit():
        user = User(username=form.username.data, email=form.email.data,
                    password_hash=generate_password_hash(form.password.data))
        db.session.add(user)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            form.username.errors.append('Имя или адрес почты уже занят.')
        else:
            return enter(user)
    return render_template('register.html', form=form)


@app.route('/login', methods=['GET', 'POST'])
def login():
    if session.get('user_id'):
        return redirect(url_for('profile'))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and check_password_hash(user.password_hash, form.password.data):
            return enter(user)
        form.password.errors.append('Неверное имя или пароль.')
    return render_template('login.html', form=form)


@app.get('/')
@app.get('/profile')
def profile():
    user = db.session.get(User, session['user_id']) if session.get('user_id') else None
    if not user:
        session.clear()
        return redirect(url_for('login'))
    return render_template('profile.html', user=user, form=FlaskForm())


@app.post('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


if __name__ == '__main__':
    app.run()
