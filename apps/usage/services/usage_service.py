
from django.db import transaction
from decimal import Decimal
from apps.ai.contracts import TokenUsage
from apps.conversations.models import Conversation, Message
from apps.usage.models import AIUsageRecord
from django.db.models import Count, Sum
from apps.usage.services.pricing_service import PricingService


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

        pricing = PricingService.get_model_pricing(
            provider=provider,
            model=model,
        )

        costs = {
            "input_cost": Decimal("0"),
            "output_cost": Decimal("0"),
            "total_cost": Decimal("0"),
        }

        currency = "USD"

        if pricing:
            costs = PricingService.calculate_cost(
                input_tokens=usage.input_tokens,
                output_tokens=usage.output_tokens,
                pricing=pricing,
            )
            currency = pricing.currency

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
            input_cost=costs["input_cost"],
            output_cost=costs["output_cost"],
            total_cost=costs["total_cost"],
            currency=currency,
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



    @staticmethod
    def get_cost_by_user(*, user, start_date=None, end_date=None):
        queryset = AIUsageRecord.objects.filter(user=user)

        if start_date:
            queryset = queryset.filter(created_at__gte=start_date)

        if end_date:
            queryset = queryset.filter(created_at__lte=end_date)

        result = queryset.aggregate(
            total_requests=Count("id"),
            input_cost=Sum("input_cost"),
            output_cost=Sum("output_cost"),
            total_cost=Sum("total_cost"),
        )

        return {
            key: value or Decimal("0")
            for key, value in result.items()
        }


    @staticmethod
    def get_cost_by_conversation(*, conversation):
        result = AIUsageRecord.objects.filter(
            conversation=conversation,
        ).aggregate(
            total_requests=Count("id"),
            input_cost=Sum("input_cost"),
            output_cost=Sum("output_cost"),
            total_cost=Sum("total_cost"),
        )

        return {
            key: value or Decimal("0")
            for key, value in result.items()
        }


    @staticmethod
    def get_cost_by_model(*, user, start_date=None, end_date=None):
        queryset = AIUsageRecord.objects.filter(user=user)

        if start_date:
            queryset = queryset.filter(created_at__gte=start_date)

        if end_date:
            queryset = queryset.filter(created_at__lte=end_date)

        return queryset.values(
            "provider",
            "model",
            "currency",
        ).annotate(
            total_requests=Count("id"),
            input_cost=Sum("input_cost"),
            output_cost=Sum("output_cost"),
            total_cost=Sum("total_cost"),
        ).order_by("-total_cost")


    @staticmethod
    def get_usage_overview_analytics(*, user, start_date=None, end_date=None):
        token_usage = UsageService.get_usage_by_user(
            user=user,
            start_date=start_date,
            end_date=end_date,
        )

        cost_usage = UsageService.get_cost_by_user(
            user=user,
            start_date=start_date,
            end_date=end_date,
        )

        return {
            "total_requests": token_usage["total_requests"],
            "tokens": {
                "input": token_usage["input_tokens"],
                "output": token_usage["output_tokens"],
                "total": token_usage["total_tokens"],
            },
            "cost": {
                "input": cost_usage["input_cost"],
                "output": cost_usage["output_cost"],
                "total": cost_usage["total_cost"],
                "currency": "USD",
            },
        }


    @staticmethod
    def get_model_usage_analytics(
        *,
        user,
        start_date=None,
        end_date=None,
    ):
        token_usage = UsageService.get_usage_by_model(
            user=user,
            start_date=start_date,
            end_date=end_date,
        )

        cost_usage = UsageService.get_cost_by_model(
            user=user,
            start_date=start_date,
            end_date=end_date,
        )

        cost_lookup = {
            (item["provider"], item["model"], item["currency"]): item
            for item in cost_usage
        }

        results = []

        for item in token_usage:
            key = (
                item["provider"],
                item["model"],
                "USD",
            )

            cost = cost_lookup.get(key, {})

            results.append({
                **item,
                "input_cost": cost.get("input_cost", Decimal("0")),
                "output_cost": cost.get("output_cost", Decimal("0")),
                "total_cost": cost.get("total_cost", Decimal("0")),
                "currency": key[2],
            })

        return results



    @staticmethod
    def get_conversation_usage_analytics(*, conversation):
        token_usage = UsageService.get_usage_by_conversation(
            conversation=conversation,
        )

        cost_usage = UsageService.get_cost_by_conversation(
            conversation=conversation,
        )

        return {
            "total_requests": token_usage["total_requests"],
            "tokens": {
                "input": token_usage["input_tokens"],
                "output": token_usage["output_tokens"],
                "total": token_usage["total_tokens"],
            },
            "cost": {
                "input": cost_usage["input_cost"],
                "output": cost_usage["output_cost"],
                "total": cost_usage["total_cost"],
                "currency": "USD",
            },
        }
