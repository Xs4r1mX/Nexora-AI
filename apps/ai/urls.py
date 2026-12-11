
from django.urls import path

from apps.ai.views.ai_models import AvailableModelListView


urlpatterns = [
    path(
        "models/",
        AvailableModelListView.as_view(),
        name="available-models",
    ),
]
