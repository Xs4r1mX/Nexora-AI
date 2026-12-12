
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
