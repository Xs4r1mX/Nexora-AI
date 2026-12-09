
from django.urls import path

from apps.conversations.views import (
    ConversationListView,
    ConversationView,
    ConversationMessageListView,
    ChatView,
)


urlpatterns = [
    path(
        "",
        ConversationListView.as_view(),
        name="conversation-list",
    ),
    path(
        "<uuid:conversation_uuid>/",
        ConversationView.as_view(),
        name="conversation-detail",
    ),
    path(
        "<uuid:conversation_uuid>/messages/",
        ConversationMessageListView.as_view(),
        name="conversation-messages",
    ),
    path("chat/", ChatView.as_view(), name="chat"),
]
