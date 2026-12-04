
from rest_framework import serializers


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
