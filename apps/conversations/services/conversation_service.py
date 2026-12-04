from typing import Any
from uuid import UUID

from django.contrib.auth.base_user import AbstractBaseUser
from django.db.models import QuerySet

from apps.conversations.models import Conversation


class ConversationService:

    @staticmethod
    def create_conversation(
        user: AbstractBaseUser,
        data: dict[str, Any],
    ) -> Conversation:
        """
        Create a conversation for the authenticated user.
        """

        return Conversation.objects.create(
            user=user,
            **data,
        )

    @staticmethod
    def get_user_conversations(
        user: AbstractBaseUser,
    ) -> QuerySet[Conversation]:
        """
        Return conversations belonging to a user.
        """

        return Conversation.objects.filter(user=user)

    @staticmethod
    def get_conversation(
        user: AbstractBaseUser,
        conversation_uuid: UUID,
    ) -> Conversation:
        """
        Retrieve a conversation while enforcing ownership.

        Raises Conversation.DoesNotExist if it does not exist
        or does not belong to the supplied user.
        """

        return Conversation.objects.get(
            user=user,
            uuid=conversation_uuid,
        )

    @staticmethod
    def update_conversation(
        conversation: Conversation,
        data: dict[str, Any],
    ) -> Conversation:
        """
        Update permitted conversation fields.
        """

        allowed_fields = {
            "title",
            "system_prompt",
            "generation_settings",
        }

        updated_fields = []

        for field, value in data.items():
            if field not in allowed_fields:
                continue

            setattr(conversation, field, value)
            updated_fields.append(field)

        if updated_fields:
            conversation.save(
                update_fields=[*updated_fields, "updated_at"]
            )

        return conversation

    @staticmethod
    def delete_conversation(conversation: Conversation) -> None:
        """
        Delete a conversation and its associated messages.
        """

        conversation.delete()