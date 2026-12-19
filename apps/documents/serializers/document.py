
from rest_framework import serializers


class DocumentUploadRequestSerializer(serializers.Serializer):
    title = serializers.CharField(
        max_length=255,
        required=False,
        allow_blank=True,
    )

    original_filename = serializers.CharField(
        max_length=255,
    )

    file_size = serializers.IntegerField(
        min_value=1,
    )

    mime_type = serializers.CharField(
        max_length=100,
    )


class DocumentResponseSerializer(serializers.Serializer):
    uuid = serializers.UUIDField()
    title = serializers.CharField()
    original_filename = serializers.CharField()
    file_type = serializers.CharField()
    mime_type = serializers.CharField()
    file_size = serializers.IntegerField()
    status = serializers.CharField()
    failure_reason = serializers.CharField(read_only=True)
    page_count = serializers.IntegerField()
    total_chunks = serializers.IntegerField()
    processed_at = serializers.DateTimeField(read_only=True, allow_null=True)
    created_at = serializers.DateTimeField()
    updated_at = serializers.DateTimeField()

class DocumentProcessingResponseSerializer(serializers.Serializer):
    uuid = serializers.UUIDField()
    status = serializers.CharField()
    page_count = serializers.IntegerField()
    processed_at = serializers.DateTimeField()

