from django.db import models

from apps.shops.models import Shop


class Product(models.Model):
    name = models.CharField(max_length=500)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Product'
        verbose_name_plural = 'Products'
        indexes = [
            models.Index(fields=['name']),
        ]

    def __str__(self):
        return self.name


class ShopProduct(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='shop_products')
    shop = models.ForeignKey(Shop, on_delete=models.CASCADE, related_name='shop_products')
    external_id = models.CharField(max_length=100)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('product', 'shop')
        verbose_name = 'Shop Product'
        verbose_name_plural = 'Shop Products'

    def __str__(self):
        return f"{self.shop.name} - {self.product.name} (ID: {self.external_id})"


class PriceRecord(models.Model):
    shop_product = models.ForeignKey(
        ShopProduct, on_delete=models.CASCADE, related_name='price_records'
    )
    price_usd = models.DecimalField(max_digits=12, decimal_places=2)
    recorded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Price Record'
        verbose_name_plural = 'Price Records'
        indexes = [
            models.Index(fields=['shop_product', 'recorded_at']),
            models.Index(fields=['recorded_at']),
        ]

    def __str__(self):
        return f"{self.shop_product} - ${self.price_usd} at {self.recorded_at}"
