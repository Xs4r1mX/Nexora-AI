
from rest_framework import serializers
from apps.conversations.models import Message


class CreateMessageSerializer(serializers.Serializer):

    content = serializers.CharField(
        max_length=30000,
        trim_whitespace=True,
    )

    def validate_content(self, value: str) -> str:
        if not value:
            raise serializers.ValidationError(
                "Message content cannot be empty."
            )

        return value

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
