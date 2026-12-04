
from uuid import UUID

from django.core.exceptions import ObjectDoesNotExist
from rest_framework.exceptions import NotFound
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.conversations.serializers import MessageSerializer
from apps.conversations.services.conversation_service import (
    ConversationService,
)
from apps.conversations.services.message_service import MessageService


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
