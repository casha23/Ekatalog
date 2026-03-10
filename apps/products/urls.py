from django.urls import path

from apps.alerts.views import ProductAlertCreateView

from .views import (
    ProductDetailView,
    ProductListView,
    ProductPriceHistoryView,
    ProductPricesView,
)

urlpatterns = [
    path('', ProductListView.as_view(), name='product-list'),
    path('<int:pk>/', ProductDetailView.as_view(), name='product-detail'),
    path('<int:pk>/prices/', ProductPricesView.as_view(), name='product-prices'),
    path('<int:pk>/history/', ProductPriceHistoryView.as_view(), name='product-history'),
    path('<int:pk>/alerts/', ProductAlertCreateView.as_view(), name='product-alert-create'),
]
