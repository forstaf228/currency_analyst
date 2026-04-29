import requests
import xml.etree.ElementTree as ET
from django.core.management.base import BaseCommand
from django.utils import timezone
from currency.models import Currency, ExchangeRate

class Command(BaseCommand):
    help = 'Fetch exchange rates from Central Bank of Russia'
    
    def handle(self, *args, **options):
        url = 'http://www.cbr.ru/scripts/XML_daily.asp'
        
        try:
            response = requests.get(url)
            response.raise_for_status()
            
            root = ET.fromstring(response.content)
            today = timezone.now().date()
            
            count = 0
            
            for valute in root.findall('Valute'):
                code = valute.find('CharCode').text
                name = valute.find('Name').text
                nominal = int(valute.find('Nominal').text)
                rate = float(valute.find('Value').text.replace(',', '.'))
                
                currency, created = Currency.objects.get_or_create(
                    code=code,
                    defaults={'name': name, 'nominal': nominal}
                )
                
                ExchangeRate.objects.update_or_create(
                    currency=currency,
                    date=today,
                    defaults={'rate': rate / nominal}
                )
                count += 1
            
            self.stdout.write(self.style.SUCCESS(
                f'Successfully updated {count} currencies for {today}'
            ))
            
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Error: {e}'))