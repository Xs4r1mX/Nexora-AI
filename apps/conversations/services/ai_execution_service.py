
from django.utils import timezone
from django.db import transaction
from apps.ai.contracts import AIMessage, AIRequest
from apps.ai.services.ai_service import AIService
from apps.conversations.models import Conversation, Message
from apps.conversations.services.conversation_service import ConversationService
from apps.conversations.services.message_service import MessageService
from apps.conversations.services.context_builder import ContextBuilder
from apps.usage.services import UsageService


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
            messages = ContextBuilder.build(conversation)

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

            with transaction.atomic():
                MessageService.complete_assistant_message(
                    message=assistant_message,
                    content=response.content,
                    provider=response.provider,
                    model=response.model,
                    input_tokens=response.usage.input_tokens,
                    output_tokens=response.usage.output_tokens,
                    total_tokens=response.usage.total_tokens,
                )

                usage_record = UsageService.record_usage(
                    user=user,
                    conversation=conversation,
                    message=assistant_message,
                    operation="chat",
                    provider=response.provider,
                    model=response.model,
                    usage=response.usage,
                )

            return {
                "conversation": conversation,
                "user_message": user_message,
                "assistant_message": assistant_message,
                "usage": response.usage,
                "usage_record": usage_record,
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
