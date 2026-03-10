from rest_framework import serializers

from .models import PriceAlert


class PriceAlertSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)

    class Meta:
        model = PriceAlert
        fields = (
            'id',
            'product',
            'product_name',
            'target_price',
            'currency_code',
            'is_active',
            'created_at',
            'triggered_at',
        )
        read_only_fields = ('is_active', 'created_at', 'triggered_at')

    def validate_currency_code(self, value):
        return value.upper()


class PriceAlertCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = PriceAlert
        fields = ('product', 'target_price', 'currency_code')

    def validate_currency_code(self, value):
        return value.upper()

    def validate(self, attrs):
        user = self.context['request'].user
        product = attrs['product']

        if PriceAlert.objects.filter(user=user, product=product, is_active=True).exists():
            raise serializers.ValidationError(
                'An active alert for this product already exists. '
                'Please deactivate the existing one first.'
            )

        return attrs

    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)
