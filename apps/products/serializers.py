from rest_framework import serializers

from .models import PriceRecord, Product, ShopProduct
from .services import get_price_trend, get_today_price_range


class ShopPriceSerializer(serializers.Serializer):
    shop_name = serializers.CharField()
    shop_slug = serializers.CharField()
    price = serializers.DecimalField(max_digits=12, decimal_places=2)
    currency = serializers.CharField()


class PricePointSerializer(serializers.Serializer):
    date = serializers.CharField()
    price = serializers.FloatField()


class ShopHistorySerializer(serializers.Serializer):
    shop_name = serializers.CharField()
    shop_slug = serializers.CharField()
    data = PricePointSerializer(many=True)


class PriceHistorySerializer(serializers.Serializer):
    shops = ShopHistorySerializer(many=True)
    average = PricePointSerializer(many=True)
    currency = serializers.CharField()


class ProductListSerializer(serializers.ModelSerializer):
    price_min = serializers.SerializerMethodField()
    price_max = serializers.SerializerMethodField()
    trend = serializers.SerializerMethodField()
    currency = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = ('id', 'name', 'price_min', 'price_max', 'trend', 'currency')

    def get_currency(self, obj):
        return self.context.get('currency', 'USD')

    def get_price_min(self, obj):
        currency = self.context.get('currency', 'USD')
        min_price, _ = get_today_price_range(obj, currency)
        return min_price

    def get_price_max(self, obj):
        currency = self.context.get('currency', 'USD')
        _, max_price = get_today_price_range(obj, currency)
        return max_price

    def get_trend(self, obj):
        return get_price_trend(obj)


class ProductDetailSerializer(serializers.ModelSerializer):
    price_min = serializers.SerializerMethodField()
    price_max = serializers.SerializerMethodField()
    currency = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = ('id', 'name', 'description', 'price_min', 'price_max', 'currency', 'created_at')

    def get_currency(self, obj):
        return self.context.get('currency', 'USD')

    def get_price_min(self, obj):
        currency = self.context.get('currency', 'USD')
        min_price, _ = get_today_price_range(obj, currency)
        return min_price

    def get_price_max(self, obj):
        currency = self.context.get('currency', 'USD')
        _, max_price = get_today_price_range(obj, currency)
        return max_price
