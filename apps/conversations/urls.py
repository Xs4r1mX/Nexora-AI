
from django.urls import path

from apps.conversations.views import (
    ConversationListCreateView,
    ConversationDetailView,
    ConversationMessageListView,
)


urlpatterns = [
    path(
        "",
        ConversationListCreateView.as_view(),
        name="conversation-list-create",
    ),
    path(
        "<uuid:conversation_uuid>/",
        ConversationDetailView.as_view(),
        name="conversation-detail",
    ),
    path(
        "<uuid:conversation_uuid>/messages/",
        ConversationMessageListView.as_view(),
        name="conversation-messages",
    ),
]
