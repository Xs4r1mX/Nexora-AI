from uuid import UUID

from django.db import transaction
from django.utils import timezone

from apps.conversations.models import Conversation, Message


class MessageService:

    @staticmethod
    def get_conversation_messages(
        conversation: Conversation,
    ):
        """
        Return messages belonging to a conversation.
        """

        return conversation.messages.all()

    @staticmethod
    @transaction.atomic
    def create_user_message(
        conversation: Conversation,
        content: str,
    ) -> Message:
        """
        Persist a user message and update conversation activity.
        """

        now = timezone.now()

        message = Message.objects.create(
            conversation=conversation,
            role=Message.Role.USER,
            content=content,
            status=Message.Status.COMPLETED,
            completed_at=now,
        )

        conversation.last_message_at = now
        conversation.save(
            update_fields=["last_message_at", "updated_at"]
        )

        return message

    @staticmethod
    @transaction.atomic
    def create_pending_assistant_message(
        conversation: Conversation,
        provider: str,
        model: str,
    ) -> Message:
        """
        Create an assistant message before starting generation.
        """

        now = timezone.now()

        message = Message.objects.create(
            conversation=conversation,
            role=Message.Role.ASSISTANT,
            content="",
            status=Message.Status.PENDING,
            provider=provider,
            model=model,
        )

        conversation.last_message_at = now
        conversation.save(
            update_fields=["last_message_at", "updated_at"]
        )

        return message

    @staticmethod
    @transaction.atomic
    def complete_assistant_message(
        message: Message,
        content: str,
        provider: str,
        model: str,
        input_tokens: int = 0,
        output_tokens: int = 0,
        total_tokens: int = 0,
    ) -> Message:
        """
        Mark assistant generation as successfully completed.
        """

        MessageService._validate_pending_assistant_message(message)

        now = timezone.now()

        message.content = content
        message.provider = provider
        message.model = model
        message.input_tokens = input_tokens
        message.output_tokens = output_tokens
        message.total_tokens = total_tokens
        message.status = Message.Status.COMPLETED
        message.completed_at = now
        message.save(
            update_fields=[
                "content",
                "status",
                "completed_at",
                "input_tokens",
                "output_tokens",
                "total_tokens",
                "updated_at",
            ]
        )

        conversation = message.conversation
        conversation.last_message_at = now
        conversation.save(
            update_fields=["last_message_at", "updated_at"]
        )

        return message

    @staticmethod
    @transaction.atomic
    def fail_assistant_message(
        message: Message,
        failure_code: str,
    ) -> Message:
        """
        Mark assistant generation as failed.
        """

        MessageService._validate_pending_assistant_message(message)

        message.status = Message.Status.FAILED
        message.failure_code = failure_code
        message.save(
            update_fields=[
                "status",
                "failure_code",
                "updated_at",
            ]
        )

        return message

    @staticmethod
    @transaction.atomic
    def interrupt_assistant_message(
        message: Message,
        partial_content: str = "",
    ) -> Message:
        """
        Mark an interrupted generation and preserve partial output.
        """

        MessageService._validate_pending_assistant_message(message)

        message.content = partial_content
        message.status = Message.Status.INTERRUPTED
        message.save(
            update_fields=[
                "content",
                "status",
                "updated_at",
            ]
        )

        return message

    @staticmethod
    def _validate_pending_assistant_message(message: Message) -> None:
        """
        Validate assistant message state before transitioning it.
        """

        if message.role != Message.Role.ASSISTANT:
            raise ValueError(
                "Only assistant messages can transition through generation states."
            )

        if message.status != Message.Status.PENDING:
            raise ValueError(
                "Only pending assistant messages can be updated."
            )