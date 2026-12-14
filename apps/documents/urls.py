
from django.urls import path

from apps.documents.views import (
    DocumentUploadRequestView,
    DocumentUploadConfirmationView,
)
from apps.documents.views.document import DocumentDownloadView, DocumentListView, DocumentProcessingView, DocumentView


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
    path("", DocumentListView.as_view(), name="document-list"),
    path(
        "<uuid:document_uuid>/",
        DocumentView.as_view(),
        name="document-detail",
    ),
    path(
        "<uuid:document_uuid>/download/",
        DocumentDownloadView.as_view(),
        name="document-download",
    ),
    path(
        "<uuid:document_uuid>/process/",
        DocumentProcessingView.as_view(),
        name="document-process",
    ),
]
