from uuid import UUID

from django.core.exceptions import ObjectDoesNotExist
from rest_framework import status
from rest_framework.exceptions import NotFound
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.conversations.serializers import (
    ConversationDetailSerializer,
    CreateMessageSerializer,
    MessageSerializer,
)
from apps.conversations.services.ai_execution_service import AIExecutionService
from apps.conversations.services.conversation_service import ConversationService
from apps.conversations.services.message_service import MessageService


class ChatView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = CreateMessageSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        result = AIExecutionService.execute(
            user=request.user,
            **serializer.validated_data,
        )

        return Response(
            {
                "conversation": ConversationDetailSerializer(
                    result["conversation"]
                ).data,
                "user_message": MessageSerializer(
                    result["user_message"]
                ).data,
                "assistant_message": MessageSerializer(
                    result["assistant_message"]
                ).data,
                "usage": {
                    "input_tokens": result["usage"].input_tokens,
                    "output_tokens": result["usage"].output_tokens,
                    "total_tokens": result["usage"].total_tokens,
                },
            },
            status=status.HTTP_200_OK,
        )



class ConversationMessageListView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request, conversation_uuid: UUID):
        try:
            conversation = ConversationService.get_conversation(
                user=request.user,
                conversation_uuid=conversation_uuid,
            )
        except ObjectDoesNotExist:
            raise NotFound("Conversation not found.")

        messages = MessageService.get_conversation_messages(conversation)

        serializer = MessageSerializer(messages, many=True)

        return Response(serializer.data)



