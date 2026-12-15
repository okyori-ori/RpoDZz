from decimal import Decimal
from django import forms
from django.core.validators import RegexValidator

RATES = {'standard': Decimal('1.0'), 'express': Decimal('1.5'), 'same_day': Decimal('2.0')}
DISCOUNTS = {'START5': 5, 'GO10': 10, 'PLUS15': 15}


class DeliveryForm(forms.Form):
    full_name = forms.CharField(label='ФИО отправителя', max_length=150)
    phone = forms.CharField(label='Телефон', max_length=25, validators=[
        RegexValidator(r'^\+?[0-9 ()-]+$', 'Введите телефон цифрами.')])
    origin = forms.CharField(label='Город отправки', max_length=100)
    destination = forms.CharField(label='Город получения', max_length=100)
    weight = forms.DecimalField(label='Вес, кг', min_value=Decimal('0.1'),
                                max_value=Decimal('100'), widget=forms.NumberInput(attrs={'step': 'any'}))
    delivery_type = forms.ChoiceField(label='Тип доставки', choices=[
        ('standard','Стандартная ×1'), ('express','Экспресс ×1,5'), ('same_day','В тот же день ×2')])
    promo_code = forms.CharField(label='Промокод (по желанию)', required=False)
    consent = forms.BooleanField(label='Согласен с условиями доставки')

    def clean_phone(self):
        value = self.cleaned_data['phone']
        if not 7 <= sum(c.isdigit() for c in value) <= 15:
            raise forms.ValidationError('Укажите от 7 до 15 цифр.')
        return value

    def clean_promo_code(self):
        code = self.cleaned_data['promo_code'].upper()
        if code and code not in DISCOUNTS:
            raise forms.ValidationError('Неизвестный промокод.')
        return code

    def clean(self):
        data = super().clean()
        a, b = data.get('origin'), data.get('destination')
        if a and b and a.casefold() == b.casefold():
            self.add_error('destination', 'Города должны различаться.')
        if data.get('delivery_type') == 'express' and data.get('weight', 0) > 20:
            self.add_error('weight', 'Для экспресс-доставки допустимо до 20 кг.')
        return data
