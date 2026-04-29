import requests
import xml.etree.ElementTree as ET
from django.core.management.base import BaseCommand
from datetime import datetime, timedelta
from currency.models import Currency, ExchangeRate

class Command(BaseCommand):
    help = 'Fetch historical exchange rates for last N days'
    
    def add_arguments(self, parser):
        parser.add_argument('--days', type=int, default=30, help='Number of days to fetch')
    
    def handle(self, *args, **options):
        days = options['days']
        end_date = datetime.now().date()
        start_date = end_date - timedelta(days=days)
        
        current_date = start_date
        success_count = 0
        
        self.stdout.write(f"Загрузка данных с {start_date} по {end_date}...")
        
        while current_date <= end_date:
            try:
                # Формируем URL для конкретной даты
                date_str = current_date.strftime('%d/%m/%Y')
                url = f'http://www.cbr.ru/scripts/XML_daily.asp?date_req={date_str}'
                
                response = requests.get(url, timeout=10)
                response.raise_for_status()
                
                root = ET.fromstring(response.content)
                
                count = 0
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
                    count += 1
                
                success_count += 1
                self.stdout.write(f"✓ {current_date}: загружено {count} валют")
                
            except Exception as e:
                self.stdout.write(self.style.ERROR(f"✗ {current_date}: {e}"))
            
            # Переходим к следующему дню
            current_date += timedelta(days=1)
        
        self.stdout.write(self.style.SUCCESS(
            f"\n✅ Загружено {success_count} дней из {days}"
        ))