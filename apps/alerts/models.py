from django.conf import settings
from django.db import models

from apps.products.models import Product


class PriceAlert(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='price_alerts',
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='price_alerts',
    )
    target_price = models.DecimalField(max_digits=12, decimal_places=2)
    currency_code = models.CharField(max_length=10, default='USD')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    triggered_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ('user', 'product')
        verbose_name = 'Price Alert'
        verbose_name_plural = 'Price Alerts'

    def __str__(self):
        return (
            f"{self.user.email} - {self.product.name} "
            f"- {self.target_price} {self.currency_code}"
        )
