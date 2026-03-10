from django.urls import path

from .views import PriceAlertDetailView, PriceAlertListCreateView, ProductAlertCreateView

urlpatterns = [
    path('', PriceAlertListCreateView.as_view(), name='alert-list-create'),
    path('<int:pk>/', PriceAlertDetailView.as_view(), name='alert-detail'),
]
