
from django.utils import timezone

from apps.ai.contracts import AIMessage, AIRequest
from apps.ai.services.ai_service import AIService
from apps.conversations.models import Conversation, Message
from apps.conversations.services.conversation_service import ConversationService
from apps.conversations.services.message_service import MessageService


class AIExecutionService:

    @staticmethod
    def execute(
        *,
        user,
        content: str,
        conversation_uuid=None,
        provider: str | None = None,
        model: str | None = None,
        generation_settings: dict | None = None,
    ) -> dict:
        if conversation_uuid:
            conversation = ConversationService.get_conversation(
                user=user,
                conversation_uuid=conversation_uuid,
            )
        else:
            conversation = ConversationService.create_conversation(
                user=user,
                data={
                    "provider": provider,
                    "model": model,
                    "generation_settings": generation_settings,
                    "title": content[:200],
                },
            )

        user_message = MessageService.create_user_message(
            conversation=conversation,
            content=content,
        )

        assistant_message = MessageService.create_pending_assistant_message(
            conversation=conversation,
            provider=conversation.provider,
            model=conversation.model,
        )

        try:
            messages = AIExecutionService._build_context(conversation)

            request = AIRequest(
                messages=messages,
                model=conversation.model,
                temperature=conversation.generation_settings.get("temperature"),
                max_output_tokens=conversation.generation_settings.get(
                    "max_output_tokens"
                ),
                top_p=conversation.generation_settings.get("top_p"),
            )

            response = AIService.generate(
                request=request,
                provider=conversation.provider,
            )

            MessageService.complete_assistant_message(
                message=assistant_message,
                content=response.content,
                provider=response.provider,
                model=response.model,
            )

            return {
                "conversation": conversation,
                "user_message": user_message,
                "assistant_message": assistant_message,
                "usage": response.usage,
            }

        except Exception:
            try:
                MessageService.fail_assistant_message(
                    message=assistant_message,
                    failure_code="generation_failed",
                )
            except Exception:
                # Preserve the original generation exception.
                pass

            raise

    @staticmethod
    def _build_context(conversation: Conversation) -> list[AIMessage]:
        messages = []

        if conversation.system_prompt:
            messages.append(
                AIMessage(
                    role="system",
                    content=conversation.system_prompt,
                )
            )

        conversation_messages = (
            Message.objects.filter(
                conversation=conversation,
                status=Message.Status.COMPLETED,
            )
            .order_by("created_at", "id")
        )

        for message in conversation_messages:
            messages.append(
                AIMessage(
                    role=message.role,
                    content=message.content,
                )
            )

        return messages
