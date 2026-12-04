
from rest_framework import serializers

from apps.conversations.models import Conversation

class ConversationListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Conversation
        fields = [
            "uuid",
            "title",
            "provider",
            "model",
            "created_at",
            "updated_at",
        ]

class ConversationDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = Conversation
        fields = [
            "uuid",
            "title",
            "provider",
            "model",
            "system_prompt",
            "generation_settings",
            "created_at",
            "updated_at",
        ]


class ConversationCreateSerializer(serializers.Serializer):

    title = serializers.CharField(
        max_length=200,
        required=False,
        default="New conversation",
    )
    provider = serializers.ChoiceField(
        choices=Conversation.Provider.choices,
        required=False,
        default=Conversation.Provider.OPENAI,
    )
    model = serializers.CharField(
        max_length=100,
        required=False,
        allow_blank=True,
        default="",
    )
    system_prompt = serializers.CharField(
        required=False,
        allow_blank=True,
        default="",
    )
    generation_settings = serializers.DictField(
        required=False,
        default=dict,
    )

    def validate_title(self, value: str) -> str:
        value = value.strip()

        if not value:
            raise serializers.ValidationError(
                "Conversation title cannot be empty."
            )

        return value


class ConversationUpdateSerializer(serializers.Serializer):

    title = serializers.CharField(
        max_length=200,
        required=False,
    )
    system_prompt = serializers.CharField(
        required=False,
        allow_blank=True,
    )
    generation_settings = serializers.DictField(
        required=False,
    )

    def validate_title(self, value: str) -> str:
        value = value.strip()

        if not value:
            raise serializers.ValidationError(
                "Conversation title cannot be empty."
            )

        return value
