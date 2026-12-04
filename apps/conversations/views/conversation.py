
from uuid import UUID

from rest_framework import status
from rest_framework.exceptions import NotFound
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.conversations.models import Conversation
from apps.conversations.serializers import (
    ConversationCreateSerializer,
    ConversationUpdateSerializer,
    ConversationListSerializer,
    ConversationDetailSerializer,
)
from apps.conversations.services.conversation_service import (
    ConversationService,
)


class ConversationListCreateView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):
        conversations = ConversationService.get_user_conversations(
            user=request.user
        )

        serializer = ConversationListSerializer(
            conversations,
            many=True,
        )

        return Response(serializer.data)

    def post(self, request):
        serializer = ConversationCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        conversation = ConversationService.create_conversation(
            user=request.user,
            data=serializer.validated_data,
        )

        response = ConversationDetailSerializer(conversation)

        return Response(
            response.data,
            status=status.HTTP_201_CREATED,
        )


class ConversationDetailView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request, conversation_uuid: UUID):
        conversation = self.get_conversation(
            request.user,
            conversation_uuid,
        )

        serializer = ConversationDetailSerializer(conversation)

        return Response(serializer.data)

    def patch(self, request, conversation_uuid: UUID):
        conversation = self.get_conversation(
            request.user,
            conversation_uuid,
        )

        serializer = ConversationUpdateSerializer(
            data=request.data,
            partial=True,
        )
        serializer.is_valid(raise_exception=True)

        conversation = ConversationService.update_conversation(
            conversation=conversation,
            data=serializer.validated_data,
        )

        response_serializer = ConversationDetailSerializer(conversation)

        return Response(response_serializer.data)

    def delete(self, request, conversation_uuid: UUID):
        conversation = self.get_conversation(
            request.user,
            conversation_uuid,
        )

        ConversationService.delete_conversation(conversation)

        return Response(status=status.HTTP_204_NO_CONTENT)

    def get_conversation(
        self,
        user,
        conversation_uuid: UUID,
    ) -> Conversation:
        try:
            return ConversationService.get_conversation(
                user=user,
                conversation_uuid=conversation_uuid,
            )
        except Conversation.DoesNotExist:
            raise NotFound("Conversation not found.")
