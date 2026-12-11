
from rest_framework import serializers


class UsageOverviewSerializer(serializers.Serializer):
    total_requests = serializers.IntegerField()

    tokens = serializers.DictField(
        child=serializers.IntegerField(),
    )

    cost = serializers.DictField(
        child=serializers.CharField(),
    )


class UsageDateFilterSerializer(serializers.Serializer):
    start_date = serializers.DateField(required=False)
    end_date = serializers.DateField(required=False)

    def validate(self, attrs):
        start_date = attrs.get("start_date")
        end_date = attrs.get("end_date")

        if start_date and end_date and start_date > end_date:
            raise serializers.ValidationError(
                "start_date must be before or equal to end_date."
            )

        return attrs


class ModelUsageSerializer(serializers.Serializer):
    provider = serializers.CharField()
    model = serializers.CharField()
    total_requests = serializers.IntegerField()
    input_tokens = serializers.IntegerField()
    output_tokens = serializers.IntegerField()
    total_tokens = serializers.IntegerField()
    input_cost = serializers.DecimalField(
        max_digits=16,
        decimal_places=10,
    )
    output_cost = serializers.DecimalField(
        max_digits=16,
        decimal_places=10,
    )
    total_cost = serializers.DecimalField(
        max_digits=16,
        decimal_places=10,
    )
    currency = serializers.CharField()

