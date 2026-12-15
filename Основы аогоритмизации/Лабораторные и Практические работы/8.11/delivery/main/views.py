from decimal import Decimal, ROUND_HALF_UP
from django.shortcuts import render
from .forms import DeliveryForm, RATES, DISCOUNTS


def delivery(request):
    form = DeliveryForm(request.POST if request.method == 'POST' else None)
    price = None
    if request.method == 'POST' and form.is_valid():
        data = form.cleaned_data
        base = 300 + 30 * data['weight']
        discount = DISCOUNTS.get(data['promo_code'], 0)
        total = base * RATES[data['delivery_type']] * (100 - discount) / 100
        price = total.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    return render(request, 'demo/delivery.html', {'form': form, 'price': price})
