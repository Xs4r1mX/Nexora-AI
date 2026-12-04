from rest_framework import status

from common.exceptions.base import AppException


class EmailDeliveryException(AppException):

    status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    default_message = "We could not send the email. Please try again."
