
from rest_framework import serializers
from apps.conversations.models import Message


class CreateMessageSerializer(serializers.Serializer):

    conversation_uuid = serializers.UUIDField(
        required=False,
        allow_null=True,
    )

    content = serializers.CharField(
        max_length=30000,
        trim_whitespace=True,
    )

    provider = serializers.CharField(
        required=False,
        max_length=30,
    )

    model = serializers.CharField(
        required=False,
        max_length=100,
    )

    generation_settings = serializers.DictField(
        required=False,
    )

    def validate_content(self, value: str) -> str:
        if not value.strip():
            raise serializers.ValidationError(
                "Message content cannot be empty."
            )
        return value

    def validate(self, attrs: dict) -> dict:
        conversation_uuid = attrs.get("conversation_uuid")

        if conversation_uuid and (
            "provider" in attrs
            or "model" in attrs
            or "generation_settings" in attrs
        ):
            raise serializers.ValidationError(
                "AI configuration can only be supplied when creating a conversation."
            )

        return attrs

class MessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Message
        fields = [
            "id",
            "conversation",
            "role",
            "content",
            "status",
            "provider",
            "model",
            "input_tokens",
            "output_tokens",
            "total_tokens",
            "failure_code",
            "completed_at",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "created_at",
            "updated_at",
        ]
