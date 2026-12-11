
from django.db.models import QuerySet

from apps.ai.models import AIModel


class AIModelService:

    @staticmethod
    def get_active_models(
        *,
        provider: str | None = None,
    ) -> QuerySet[AIModel]:

        queryset = AIModel.objects.filter(is_active=True)

        if provider:
            queryset = queryset.filter(provider=provider)

        return queryset

    @staticmethod
    def get_model(
        *,
        provider: str,
        model_id: str,
    ) -> AIModel | None:

        return AIModel.objects.filter(
            provider=provider,
            model_id=model_id,
            is_active=True,
        ).first()

    @staticmethod
    def is_model_available(
        *,
        provider: str,
        model_id: str,
    ) -> bool:

        return AIModel.objects.filter(
            provider=provider,
            model_id=model_id,
            is_active=True,
        ).exists()
