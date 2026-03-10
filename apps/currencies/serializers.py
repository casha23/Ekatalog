from rest_framework import serializers

from .models import CurrencyRate


class CurrencyRateSerializer(serializers.ModelSerializer):
    class Meta:
        model = CurrencyRate
        fields = ('currency_code', 'currency_name', 'uah_per_unit', 'date')


class CurrencySerializer(serializers.Serializer):
    currency_code = serializers.CharField()
    currency_name = serializers.CharField()
