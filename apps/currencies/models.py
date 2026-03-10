from django.db import models


class CurrencyRate(models.Model):
    currency_code = models.CharField(max_length=10)
    currency_name = models.CharField(max_length=100)
    uah_per_unit = models.DecimalField(max_digits=18, decimal_places=6)
    date = models.DateField()

    class Meta:
        unique_together = ('currency_code', 'date')
        verbose_name = 'Currency Rate'
        verbose_name_plural = 'Currency Rates'
        indexes = [
            models.Index(fields=['currency_code', 'date']),
        ]

    def __str__(self):
        return f"{self.currency_code}: {self.uah_per_unit} UAH ({self.date})"
