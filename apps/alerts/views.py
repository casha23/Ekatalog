from rest_framework import generics, permissions, status
from rest_framework.response import Response

from .models import PriceAlert
from .serializers import PriceAlertCreateSerializer, PriceAlertSerializer


class PriceAlertListCreateView(generics.ListCreateAPIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return PriceAlert.objects.filter(
            user=self.request.user
        ).select_related('product').order_by('-created_at')

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return PriceAlertCreateSerializer
        return PriceAlertSerializer


class PriceAlertDetailView(generics.RetrieveDestroyAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = PriceAlertSerializer

    def get_queryset(self):
        return PriceAlert.objects.filter(user=self.request.user)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.is_active = False
        instance.save()
        return Response(status=status.HTTP_204_NO_CONTENT)


class ProductAlertCreateView(generics.CreateAPIView):
    """Create an alert for a specific product (used from the product detail page)."""
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = PriceAlertCreateSerializer

    def create(self, request, *args, **kwargs):
        product_id = self.kwargs['pk']
        data = request.data.copy()
        data['product'] = product_id
        serializer = self.get_serializer(data=data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)
        return Response(
            PriceAlertSerializer(serializer.instance).data,
            status=status.HTTP_201_CREATED,
            headers=headers,
        )
