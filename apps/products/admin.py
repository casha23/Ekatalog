from django.contrib import admin

from .models import PriceRecord, Product, ShopProduct


class ShopProductInline(admin.TabularInline):
    model = ShopProduct
    extra = 0
    readonly_fields = ('created_at',)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'created_at', 'updated_at')
    search_fields = ('name',)
    inlines = [ShopProductInline]


@admin.register(ShopProduct)
class ShopProductAdmin(admin.ModelAdmin):
    list_display = ('product', 'shop', 'external_id', 'is_active')
    list_filter = ('shop', 'is_active')
    search_fields = ('product__name', 'external_id')


@admin.register(PriceRecord)
class PriceRecordAdmin(admin.ModelAdmin):
    list_display = ('shop_product', 'price_usd', 'recorded_at')
    list_filter = ('shop_product__shop', 'recorded_at')
    search_fields = ('shop_product__product__name',)
