from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, generics
from rest_framework.response import Response
from rest_framework.views import APIView

from .filters import ProductFilter
from .models import Product
from .serializers import (
    PriceHistorySerializer,
    ProductDetailSerializer,
    ProductListSerializer,
    ShopPriceSerializer,
)
from .services import get_current_shop_prices, get_price_history

VALID_SORT_FIELDS = {'price', '-price', 'trend', '-trend', 'name', '-name'}


class ProductListView(generics.ListAPIView):
    serializer_class = ProductListSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_class = ProductFilter
    ordering_fields = ['name']
    ordering = ['name']

    def get_queryset(self):
        return Product.objects.prefetch_related('shop_products__price_records').all()

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['currency'] = self.request.query_params.get('currency', 'USD').upper()
        return context

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        currency = request.query_params.get('currency', 'USD').upper()
        sort_by = request.query_params.get('sort_by', 'name')

        page = self.paginate_queryset(queryset)
        items = page if page is not None else queryset

        serializer = self.get_serializer(items, many=True)
        data = serializer.data

        # Client-side sorting by price or trend since these are computed fields
        if sort_by in ('price', '-price'):
            reverse = sort_by.startswith('-')
            data = sorted(
                data,
                key=lambda x: (x['price_min'] is None, x['price_min'] or 0),
                reverse=reverse,
            )
        elif sort_by in ('trend', '-trend'):
            trend_order = {'up': 0, 'stable': 1, 'down': 2, 'unknown': 3}
            reverse = sort_by.startswith('-')
            data = sorted(
                data,
                key=lambda x: trend_order.get(x['trend'], 3),
                reverse=reverse,
            )

        if page is not None:
            return self.get_paginated_response(data)
        return Response(data)


class ProductDetailView(generics.RetrieveAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductDetailSerializer

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['currency'] = self.request.query_params.get('currency', 'USD').upper()
        return context


class ProductPricesView(APIView):
    def get(self, request, pk):
        try:
            product = Product.objects.get(pk=pk)
        except Product.DoesNotExist:
            return Response({'detail': 'Not found.'}, status=404)

        currency = request.query_params.get('currency', 'USD').upper()
        prices = get_current_shop_prices(product, currency)
        serializer = ShopPriceSerializer(prices, many=True)
        return Response(serializer.data)


class ProductPriceHistoryView(APIView):
    def get(self, request, pk):
        try:
            product = Product.objects.get(pk=pk)
        except Product.DoesNotExist:
            return Response({'detail': 'Not found.'}, status=404)

        currency = request.query_params.get('currency', 'USD').upper()
        history = get_price_history(product, currency)
        serializer = PriceHistorySerializer(history)
        return Response(serializer.data)
