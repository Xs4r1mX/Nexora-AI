
from django.urls import path

from apps.documents.views import (
    DocumentUploadRequestView,
    DocumentUploadConfirmationView,
)


urlpatterns = [
    path(
        "upload/",
        DocumentUploadRequestView.as_view(),
        name="document-upload",
    ),
    path(
        "<uuid:document_uuid>/confirm/",
        DocumentUploadConfirmationView.as_view(),
        name="document-upload-confirm",
    ),
]
