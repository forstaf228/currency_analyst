from django.core.management.base import BaseCommand
from django.core.management import call_command
from currency.models import ExchangeRate


class Command(BaseCommand):
    help = 'Setup project with initial data'

    def handle(self, *args, **options):
        self.stdout.write("🚀 Настройка проекта...")

        # Проверяем, есть ли данные
        if ExchangeRate.objects.count() == 0:
            self.stdout.write(" Загрузка текущих курсов...")
            call_command('fetch_rates')

            self.stdout.write(" Загрузка истории за 30 дней...")
            call_command('fetch_history', days=30)

            self.stdout.write(self.style.SUCCESS(" Проект настроен!"))
        else:
            self.stdout.write(self.style.SUCCESS(" Данные уже есть!"))