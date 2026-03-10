from django.contrib import admin

from .models import PriceAlert


@admin.register(PriceAlert)
class PriceAlertAdmin(admin.ModelAdmin):
    list_display = ('user', 'product', 'target_price', 'currency_code', 'is_active', 'triggered_at')
    list_filter = ('is_active', 'currency_code')
    search_fields = ('user__email', 'product__name')
    readonly_fields = ('triggered_at', 'created_at')
