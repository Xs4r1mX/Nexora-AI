
from rest_framework import serializers

from apps.ai.models import AIModel


class AIModelQuerySerializer(serializers.Serializer):
    provider = serializers.ChoiceField(
        choices=AIModel.Provider.choices,
        required=False,
    )


class AIModelResponseSerializer(serializers.Serializer):
    provider = serializers.CharField()
    model_id = serializers.CharField()
    display_name = serializers.CharField()
    description = serializers.CharField()
    context_window = serializers.IntegerField()
    max_output_tokens = serializers.IntegerField()
    supports_streaming = serializers.BooleanField()
    supports_tools = serializers.BooleanField()
    supports_vision = serializers.BooleanField()
