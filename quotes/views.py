from rest_framework.response import Response
from rest_framework.views import APIView

from .engine import draft_quote
from .serializers import QuoteRequestSerializer


class QuoteDraftView(APIView):
    def post(self, request):
        serializer = QuoteRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        result = draft_quote(
            request_id=data["request_id"],
            delivery_city=data.get("delivery_city"),
            lines=data.get("lines") or [],
        )
        return Response(result)
