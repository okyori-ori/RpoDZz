from django.test import TestCase


class DeliveryTests(TestCase):
    def send(self, **changes):
        data = dict(full_name='Иван Петров', phone='+79000000000', origin='Тула',
                    destination='Омск', weight='10', delivery_type='standard', consent='on')
        return self.client.post('/', {**data, **changes}).context

    def test_rates(self):
        for kind, expected in [('standard',600), ('express',900), ('same_day',1200)]:
            self.assertEqual(self.send(delivery_type=kind)['price'], expected)
        self.assertEqual(self.send(promo_code='go10')['price'], 540)
        self.assertEqual(self.send(weight='0.1')['price'], 303)
        self.assertEqual(self.send(weight='100')['price'], 3300)
        self.assertEqual(self.send(weight='20',delivery_type='express')['price'], 1350)

    def test_invalid(self):
        for changes in [dict(weight='0'),dict(weight='101'),dict(consent=''),
                        dict(destination=' тула '),dict(promo_code='xxx'),
                        dict(weight='20.1',delivery_type='express')]:
            self.assertIsNone(self.send(**changes)['price'])
