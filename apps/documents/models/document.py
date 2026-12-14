
from django.conf import settings
from django.db import models

from common.models.base import BaseModel


class Document(BaseModel):

    class Status(models.TextChoices):
        PENDING_UPLOAD = "pending_upload", "Pending Upload"
        UPLOADED = "uploaded", "Uploaded"
        PROCESSING = "processing", "Processing"
        READY = "ready", "Ready"
        FAILED = "failed", "Failed"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="documents",
    )

    title = models.CharField(max_length=255)

    original_filename = models.CharField(max_length=255)

    storage_key = models.CharField(
        max_length=500,
        unique=True,
    )

    file_type = models.CharField(max_length=20)

    mime_type = models.CharField(max_length=100)

    file_size = models.PositiveBigIntegerField()

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING_UPLOAD,
    )

    failure_reason = models.TextField(
        blank=True,
        default="",
    )

    extracted_text = models.TextField(blank=True, default="")  

    page_count = models.PositiveIntegerField(default=0)

    total_chunks = models.PositiveIntegerField(default=0)

    processed_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    class Meta:
        db_table = "ai_documents"
        ordering = ["-created_at"]
        indexes = [
            models.Index(
                fields=["user", "-created_at"],
                name="doc_user_created_idx",
            ),
            models.Index(
                fields=["user", "status"],
                name="doc_user_status_idx",
            ),
        ]

    def __str__(self):
        return f"{self.title} ({self.user_id})"
