
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.ai.serializers import (
    AIModelQuerySerializer,
    AIModelResponseSerializer,
)
from apps.ai.services.ai_model_service import AIModelService


class AvailableModelListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        query_serializer = AIModelQuerySerializer(
            data=request.query_params
        )
        query_serializer.is_valid(raise_exception=True)

        provider = query_serializer.validated_data.get("provider")

        models = AIModelService.get_active_models(
            provider=provider
        )

        response_serializer = AIModelResponseSerializer(
            models,
            many=True,
        )

        return Response({
            "results": response_serializer.data,
        })
