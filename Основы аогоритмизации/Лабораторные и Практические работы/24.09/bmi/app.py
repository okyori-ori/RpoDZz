import os
import secrets
from flask import Flask, render_template, redirect, session, url_for
from flask_wtf import FlaskForm
from wtforms import FloatField, IntegerField
from wtforms.validators import InputRequired, NumberRange, ValidationError
from wtforms.widgets import NumberInput
from math import isfinite

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY') or secrets.token_hex(32)


def limits(low, high):
    return [InputRequired(message='Заполните поле.'),
            NumberRange(low, high, message=f'Допустимый диапазон от {low} до {high}.')]


class BMIForm(FlaskForm):
    weight = FloatField('Вес (кг)', validators=limits(20, 300), widget=NumberInput(step='any'))
    height = IntegerField('Рост (см)', validators=limits(100, 250))
    age = IntegerField('Возраст (лет)', validators=limits(1, 120))

    def validate_weight(self, field):
        if field.data is not None and not isfinite(field.data):
            raise ValidationError('Введите конечное число.')


def category(bmi):
    if bmi < 18.5:
        return 'Недовес'
    if bmi < 25:
        return 'Норма'
    if bmi <= 30:
        return 'Избыток'
    return 'Ожирение'


@app.route('/', methods=['GET', 'POST'])
def index():
    form = BMIForm()
    if form.validate_on_submit():
        value = form.weight.data / (form.height.data / 100) ** 2
        session['result'] = [f'{value:.1f}', category(value), form.age.data]
        return redirect(url_for('result'))
    return render_template('index.html', form=form)


@app.get('/result')
def result():
    if 'result' not in session:
        return redirect(url_for('index'))
    value, label, age = session['result']
    return render_template('result.html', value=value, label=label, age=age)


if __name__ == '__main__':
    app.run()
