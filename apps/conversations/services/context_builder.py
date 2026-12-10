
from apps.ai.config import AIConfig
from apps.ai.contracts import AIMessage
from apps.ai.tokenizers import TokenizerFactory
from apps.conversations.models import Conversation, Message


class ContextBuilder:

    MESSAGE_OVERHEAD_TOKENS = 4

    @staticmethod
    def build(conversation: Conversation) -> list[AIMessage]:
        context_defaults = AIConfig.get_context_defaults()

        available_tokens = (
            context_defaults.max_input_tokens
            - context_defaults.reserved_tokens
        )

        if available_tokens <= 0:
            raise ValueError("Invalid AI context token budget.")

        tokenizer = TokenizerFactory.get_tokenizer()

        selected_messages = []
        used_tokens = 0

        # Preserve the system prompt.
        if conversation.system_prompt:
            system_tokens = tokenizer.count_tokens(
                conversation.system_prompt
            ) + ContextBuilder.MESSAGE_OVERHEAD_TOKENS

            if system_tokens > available_tokens:
                raise ValueError("System prompt exceeds the context token budget.")

            selected_messages.append(
                AIMessage(
                    role="system",
                    content=conversation.system_prompt,
                )
            )
            used_tokens += system_tokens

        conversation_messages = list(
            Message.objects.filter(
                conversation=conversation,
                status=Message.Status.COMPLETED,
            ).order_by("-created_at", "-id")
        )

        # Select recent messages first.
        recent_messages = []

        for message in conversation_messages:
            message_tokens = (
                tokenizer.count_tokens(message.content)
                + ContextBuilder.MESSAGE_OVERHEAD_TOKENS
            )

            if used_tokens + message_tokens > available_tokens:
                continue

            recent_messages.append(
                AIMessage(
                    role=message.role,
                    content=message.content,
                )
            )

            used_tokens += message_tokens

        # Restore chronological order.
        selected_messages.extend(reversed(recent_messages))

        return selected_messages
