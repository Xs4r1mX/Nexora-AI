
from django.urls import path

from apps.usage.views import UsageOverviewView, ModelUsageView, ConversationUsageView

urlpatterns = [
    path(
        "overview/",
        UsageOverviewView.as_view(),
        name="usage-overview",
    ),
    path("models/", ModelUsageView.as_view(), name="model-usage"),
    path(
        "conversations/<uuid:conversation_uuid>/",
        ConversationUsageView.as_view(),
        name="conversation-usage",
    ),

]
