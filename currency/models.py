# models.py
from django.db import models

class Currency(models.Model):
    """Валюта"""
    code = models.CharField(max_length=3, unique=True)  # USD, EUR, CNY
    name = models.CharField(max_length=100)             # Доллар США
    nominal = models.IntegerField(default=1)             # Номинал (1, 10, 100)
    
    def __str__(self):
        return f"{self.code} ({self.name})"

class ExchangeRate(models.Model):
    """Курс валюты на определённую дату"""
    currency = models.ForeignKey(Currency, on_delete=models.CASCADE)
    rate = models.DecimalField(max_digits=12, decimal_places=4)  # Курс к рублю
    date = models.DateField(db_index=True)
    
    class Meta:
        unique_together = ['currency', 'date']
        ordering = ['-date']
    
    def __str__(self):
        return f"{self.currency.code}: {self.rate} руб. на {self.date}"

class UserFavorite(models.Model):
    """Избранные валюты пользователя (для персонализации)"""
    user = models.ForeignKey('auth.User', on_delete=models.CASCADE)
    currency = models.ForeignKey(Currency, on_delete=models.CASCADE)
    
    class Meta:
        unique_together = ['user', 'currency']