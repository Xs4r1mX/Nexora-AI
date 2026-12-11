
from apps.ai.config import AIConfig
from apps.ai.contracts import AIMessage
from common.exceptions import AIProviderConfigurationException
from apps.ai.services import AIModelService
from apps.ai.tokenizers import TokenizerFactory
from apps.conversations.models import Conversation, Message


class ContextBuilder:

    MESSAGE_OVERHEAD_TOKENS = 4

    @classmethod
    def build(cls, conversation: Conversation) -> list[AIMessage]:
        model_config = AIModelService.get_model(
            provider=conversation.provider,
            model_id=conversation.model,
        )

        if not model_config:
            raise AIProviderConfigurationException(
                f"Model '{conversation.model}' is not available "
                f"for provider '{conversation.provider}'."
            )

        defaults = AIConfig.get_context_defaults()

        available_tokens = min(
            model_config.context_window,
            defaults.max_input_tokens,
        ) - defaults.reserved_tokens

        if available_tokens <= 0:
            raise ValueError("Invalid AI context token budget.")

        tokenizer = TokenizerFactory.get_tokenizer()

        selected_messages = []
        used_tokens = 0

        # Preserve system prompt.
        if conversation.system_prompt:
            system_tokens = cls._count_message_tokens(
                tokenizer,
                conversation.system_prompt,
            )

            if system_tokens > available_tokens:
                raise ValueError(
                    "System prompt exceeds the context token budget."
                )

            selected_messages.append(
                AIMessage(
                    role="system",
                    content=conversation.system_prompt,
                )
            )
            used_tokens += system_tokens

        messages = list(
            Message.objects.filter(
                conversation=conversation,
                status=Message.Status.COMPLETED,
            ).order_by("created_at", "id")
        )

        if not messages:
            return selected_messages

        turns = cls._group_messages_into_turns(messages)

        if not turns or turns[-1][0].role != Message.Role.USER:
            raise ValueError("Latest conversation turn is invalid.")

        # Latest user message must always fit.
        latest_turn = turns[-1]

        latest_turn_tokens = sum(
            cls._count_message_tokens(tokenizer, message.content)
            for message in latest_turn
        )

        if used_tokens + latest_turn_tokens > available_tokens:
            raise ValueError(
                "Latest user message exceeds the available context budget."
            )

        selected_turns = [latest_turn]
        used_tokens += latest_turn_tokens

        # Select previous complete turns, newest first.
        for turn in reversed(turns[:-1]):

            # Only complete user-assistant turns are included.
            if (
                len(turn) < 2
                or turn[0].role != Message.Role.USER
                or turn[-1].role != Message.Role.ASSISTANT
            ):
                continue

            turn_tokens = sum(
                cls._count_message_tokens(tokenizer, message.content)
                for message in turn
            )

            if used_tokens + turn_tokens > available_tokens:
                break

            selected_turns.append(turn)
            used_tokens += turn_tokens

        # Restore chronological order.
        for turn in reversed(selected_turns):
            selected_messages.extend(
                AIMessage(
                    role=message.role,
                    content=message.content,
                )
                for message in turn
            )

        return selected_messages

    @classmethod
    def _count_message_tokens(cls, tokenizer, content: str) -> int:
        return (
            tokenizer.count_tokens(content)
            + cls.MESSAGE_OVERHEAD_TOKENS
        )

    @staticmethod
    def _group_messages_into_turns(
        messages: list[Message],
    ) -> list[list[Message]]:
        turns = []
        current_turn = []

        for message in messages:
            if message.role == Message.Role.USER:
                if current_turn:
                    turns.append(current_turn)

                current_turn = [message]

            elif message.role == Message.Role.ASSISTANT and current_turn:
                current_turn.append(message)

        if current_turn:
            turns.append(current_turn)

        return turns
