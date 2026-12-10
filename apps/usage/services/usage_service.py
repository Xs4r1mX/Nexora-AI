
from django.db import transaction

from apps.ai.contracts import TokenUsage
from apps.conversations.models import Conversation, Message
from apps.usage.models import AIUsageRecord
from django.db.models import Count, Sum


class UsageService:

    @staticmethod
    @transaction.atomic
    def record_usage(
        *,
        user,
        operation: str,
        provider: str,
        model: str,
        usage: TokenUsage,
        conversation: Conversation | None = None,
        message: Message | None = None,
    ) -> AIUsageRecord:

        if conversation and conversation.user_id != user.id:
            raise ValueError(
                "Conversation does not belong to the specified user."
            )

        if message:
            if message.conversation.user_id != user.id:
                raise ValueError(
                    "Message does not belong to the specified user."
                )

            if conversation and message.conversation_id != conversation.id:
                raise ValueError(
                    "Message does not belong to the specified conversation."
                )

            conversation = conversation or message.conversation

        if usage.total_tokens != (
            usage.input_tokens + usage.output_tokens
        ):
            raise ValueError("Token usage totals are inconsistent.")

        return AIUsageRecord.objects.create(
            user=user,
            conversation=conversation,
            message=message,
            operation=operation,
            provider=provider,
            model=model,
            input_tokens=usage.input_tokens,
            output_tokens=usage.output_tokens,
            total_tokens=usage.total_tokens,
        )


    @staticmethod
    def get_usage_by_user(*, user, start_date=None, end_date=None):
        queryset = AIUsageRecord.objects.filter(user=user)

        if start_date:
            queryset = queryset.filter(created_at__gte=start_date)

        if end_date:
            queryset = queryset.filter(created_at__lte=end_date)

        result = queryset.aggregate(
            total_requests=Count("id"),
            input_tokens=Sum("input_tokens"),
            output_tokens=Sum("output_tokens"),
            total_tokens=Sum("total_tokens"),
        )

        return {
            key: value or 0
            for key, value in result.items()
        }


    @staticmethod
    def get_usage_by_conversation(*, conversation):
        result = AIUsageRecord.objects.filter(
            conversation=conversation,
        ).aggregate(
            total_requests=Count("id"),
            input_tokens=Sum("input_tokens"),
            output_tokens=Sum("output_tokens"),
            total_tokens=Sum("total_tokens"),
        )

        return {
            key: value or 0
            for key, value in result.items()
        }


    @staticmethod
    def get_usage_by_model(*, user, start_date=None, end_date=None):
        queryset = AIUsageRecord.objects.filter(user=user)

        if start_date:
            queryset = queryset.filter(created_at__gte=start_date)

        if end_date:
            queryset = queryset.filter(created_at__lte=end_date)

        return queryset.values(
            "provider",
            "model",
        ).annotate(
            total_requests=Count("id"),
            input_tokens=Sum("input_tokens"),
            output_tokens=Sum("output_tokens"),
            total_tokens=Sum("total_tokens"),
        ).order_by("-total_tokens")

