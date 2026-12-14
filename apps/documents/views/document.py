
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework import status

from apps.documents.serializers import (
    DocumentUploadRequestSerializer,
    DocumentResponseSerializer,
    DocumentProcessingResponseSerializer
)
from apps.documents.services import DocumentService, DocumentProcessingService


class DocumentUploadRequestView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = DocumentUploadRequestSerializer(
            data=request.data
        )
        serializer.is_valid(raise_exception=True)

        result = DocumentService.create_upload_request(
            user=request.user,
            **serializer.validated_data,
        )

        document = result["document"]

        return Response(
            {
                "document": {
                    "uuid": str(document.uuid),
                    "title": document.title,
                    "original_filename": document.original_filename,
                    "file_type": document.file_type,
                    "file_size": document.file_size,
                    "mime_type": document.mime_type,
                    "status": document.status,
                },
                "upload": {
                    "url": result["upload_url"],
                    "method": result["method"],
                    "headers": result["headers"],
                    "expires_in": result["expires_in"],
                },
            },
            status=status.HTTP_201_CREATED,
        )


class DocumentUploadConfirmationView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, document_uuid):
        document = DocumentService.confirm_upload(
            user=request.user,
            document_uuid=str(document_uuid),
        )

        return Response(
            {
                "uuid": str(document.uuid),
                "title": document.title,
                "status": document.status,
                "file_size": document.file_size,
                "mime_type": document.mime_type,
            },
            status=status.HTTP_200_OK,
        )


class DocumentListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        documents = DocumentService.get_user_documents(
            user=request.user,
        )

        serializer = DocumentResponseSerializer(
            documents,
            many=True,
        )

        return Response({
            "results": serializer.data,
        })


class DocumentView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, document_uuid):
        document = DocumentService.get_user_document(
            user=request.user,
            document_uuid=str(document_uuid),
        )

        serializer = DocumentResponseSerializer(document)

        return Response(serializer.data)

    def delete(self, request, document_uuid):
        document = DocumentService.get_user_document(
            user=request.user,
            document_uuid=str(document_uuid),
        )

        DocumentService.delete_document(
            document=document,
        )

        return Response(
            status=status.HTTP_204_NO_CONTENT,
        )



class DocumentDownloadView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, document_uuid):
        document = DocumentService.get_user_document(
            user=request.user,
            document_uuid=str(document_uuid),
        )

        result = DocumentService.generate_download_url(
            document=document,
        )

        return Response({
            "download_url": result["download_url"],
            "expires_in": result["expires_in"],
        })


class DocumentProcessingView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, document_uuid):
        document = DocumentService.get_user_document(
            user=request.user,
            document_uuid=document_uuid,
        )

        processed_document = DocumentProcessingService.process_document(
            document=document,
        )

        response_data = {
            "uuid": processed_document.uuid,
            "status": processed_document.status,
            "page_count": processed_document.page_count,
            "processed_at": processed_document.processed_at,
        }

        serializer = DocumentProcessingResponseSerializer(
            instance=response_data
        )

        return Response(serializer.data)
