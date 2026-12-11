
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.usage.serializers import UsageOverviewSerializer
from apps.usage.services import UsageService
from apps.usage.serializers import ModelUsageSerializer, UsageDateFilterSerializer
from apps.conversations.services import ConversationService


class UsageOverviewView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        filter_serializer = UsageDateFilterSerializer(
            data=request.query_params,
        )
        filter_serializer.is_valid(raise_exception=True)

        overview = UsageService.get_usage_overview_analytics(
            user=request.user,
            **filter_serializer.validated_data,
        )

        serializer = UsageOverviewSerializer(instance=overview)

        return Response(serializer.data)


class ModelUsageView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        filter_serializer = UsageDateFilterSerializer(
            data=request.query_params,
        )
        filter_serializer.is_valid(raise_exception=True)

        results = UsageService.get_model_usage_analytics(
            user=request.user,
            **filter_serializer.validated_data,
        )

        serializer = ModelUsageSerializer(
            instance=results,
            many=True,
        )

        return Response({"results": serializer.data})


class ConversationUsageView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, conversation_uuid):
        conversation = ConversationService.get_conversation(
            user=request.user,
            conversation_uuid=conversation_uuid,
        )

        analytics = UsageService.get_conversation_usage_analytics(
            conversation=conversation,
        )

        serializer = UsageOverviewSerializer(instance=analytics)

        return Response(serializer.data)
