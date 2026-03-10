from django.contrib import admin

from .models import CurrencyRate


@admin.register(CurrencyRate)
class CurrencyRateAdmin(admin.ModelAdmin):
    list_display = ('currency_code', 'currency_name', 'uah_per_unit', 'date')
    list_filter = ('currency_code', 'date')
    search_fields = ('currency_code', 'currency_name')
    ordering = ('-date', 'currency_code')
