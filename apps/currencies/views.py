from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import CurrencySerializer
from .services import get_available_currencies


class CurrencyListView(APIView):
    permission_classes = []

    def get(self, request):
        currencies = get_available_currencies()
        serializer = CurrencySerializer(currencies, many=True)
        return Response(serializer.data)
