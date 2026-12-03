from rest_framework import serializers


class QuoteLineSerializer(serializers.Serializer):
    request = serializers.CharField()
    qty = serializers.IntegerField(required=False, allow_null=True, default=None)
    unit = serializers.CharField(required=False, allow_null=True, default=None)


class QuoteRequestSerializer(serializers.Serializer):
    request_id = serializers.CharField()
    delivery_city = serializers.CharField(
        required=False, allow_null=True, default=None
    )
    lines = QuoteLineSerializer(many=True, required=False)
