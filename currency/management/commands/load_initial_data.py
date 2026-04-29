import requests
import xml.etree.ElementTree as ET
from django.core.management.base import BaseCommand
from datetime import datetime, timedelta
from currency.models import Currency, ExchangeRate


class Command(BaseCommand):
    help = 'Load last 30 days of historical data'

    def handle(self, *args, **options):
        if ExchangeRate.objects.count() > 0:
            self.stdout.write("Данные уже есть, пропускаем загрузку")
            return

        self.stdout.write("Первоначальная загрузка данных за 30 дней...")

        end_date = datetime.now().date()
        start_date = end_date - timedelta(days=30)
        current_date = start_date
        total = 0

        while current_date <= end_date:
            try:
                date_str = current_date.strftime('%d/%m/%Y')
                url = f'http://www.cbr.ru/scripts/XML_daily.asp?date_req={date_str}'
                response = requests.get(url)
                root = ET.fromstring(response.content)

                for valute in root.findall('Valute'):
                    code = valute.find('CharCode').text
                    name = valute.find('Name').text
                    nominal = int(valute.find('Nominal').text)
                    rate = float(valute.find('Value').text.replace(',', '.'))

                    currency, _ = Currency.objects.get_or_create(
                        code=code,
                        defaults={'name': name, 'nominal': nominal}
                    )

                    ExchangeRate.objects.update_or_create(
                        currency=currency,
                        date=current_date,
                        defaults={'rate': rate / nominal}
                    )

                total += 1
            except:
                pass

            current_date += timedelta(days=1)

        self.stdout.write(self.style.SUCCESS(f'✅ Загружено {total} дней'))