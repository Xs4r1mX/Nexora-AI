from datetime import timedelta

from django.conf import settings
from django.contrib.auth.hashers import check_password
from django.db import transaction
from django.utils import timezone

from common.exceptions.iam import (
    EmailNotVerifiedException,
    InactiveUserException,
    IncorrectPasswordException,
    InvalidPasswordResetTokenException,
    UserNotFoundException,
)
from apps.iam.models import PasswordResetToken, User
from apps.iam.services.token_service import TokenService
from common.constants import EmailTopic
from common.exceptions import EmailDeliveryException
from apps.notifications.services import EmailService


class PasswordService:

    @staticmethod
    def change_password(
        *,
        user,
        old_password,
        new_password,
    ):
        """
        Change password for authenticated user.
        """

        if not check_password(old_password, user.password):

            raise IncorrectPasswordException("Current password is incorrect.")

        if old_password == new_password:

            raise IncorrectPasswordException(
                "New password cannot be same as old password."
            )

        user.set_password(new_password)

        user.save(update_fields=["password"])

        TokenService.logout_all_devices(user)

        PasswordService._notify_password_changed(user)

        return user

    @staticmethod
    @transaction.atomic
    def _create_password_reset_token(user):
        """
        Create a new password reset token.

        Any existing unused tokens are removed so
        only one active reset token exists per user.
        """

        PasswordResetToken.objects.filter(
            user=user,
            is_used=False,
        ).delete()

        expires_at = timezone.now() + timedelta(
            minutes=settings.PASSWORD_RESET_TOKEN_EXPIRY_MINUTES
        )

        return PasswordResetToken.objects.create(
            user=user,
            expires_at=expires_at,
        )

    @staticmethod
    def request_password_reset(
        email: str,
    ):
        """
        Handle forgot password request.
        """

        user = User.objects.filter(email=email).first()

        if not user:
            raise UserNotFoundException()

        # Optional security check
        if not user.is_active:
            raise InactiveUserException()

        if not user.is_verified:
            raise EmailNotVerifiedException()

        reset_token = PasswordService._create_password_reset_token(user)

        PasswordService._send_password_reset_email(
            user,
            reset_token,
        )

    @staticmethod
    def _send_password_reset_email(
        user,
        reset_token,
    ):
        """
        Send password reset email.
        """

        reset_url = (
            f"{settings.PASSWORD_RESET_FRONTEND_URL}" f"?token={reset_token.token}"
        )

        EmailService.send_email(
            topic=EmailTopic.PASSWORD_RESET,
            subject="Reset your account password",
            recipient=user.email,
            user=user,
            html_template="emails/auth/reset_password.html",
            text_template="emails/auth/reset_password.txt",
            context={
                "first_name": user.first_name,
                "reset_url": reset_url,
                "expiry_minutes": settings.PASSWORD_RESET_TOKEN_EXPIRY_MINUTES,
            },
        )

    @staticmethod
    def _validate_password_reset_token(
        token: str,
    ):
        """
        Validate password reset token.

        Returns:
            PasswordResetToken instance
        """

        reset_token = (
            PasswordResetToken.objects.select_related("user")
            .filter(token=token)
            .first()
        )

        if not reset_token:
            raise InvalidPasswordResetTokenException()

        if reset_token.is_used:
            raise InvalidPasswordResetTokenException(
                "Password reset token has already been used."
            )

        if reset_token.is_expired:
            raise InvalidPasswordResetTokenException(
                "Password reset token has expired."
            )

        if not reset_token.user.is_active:
            raise InactiveUserException("User account is inactive.")

        return reset_token

    @staticmethod
    @transaction.atomic
    def reset_password(
        *,
        token,
        new_password,
    ):
        """
        Reset user password using
        password reset token.
        """

        reset_token = PasswordService._validate_password_reset_token(token)

        user = reset_token.user

        # Update password
        user.set_password(new_password)

        user.save(update_fields=["password"])

        # Mark reset token as consumed
        reset_token.mark_as_used()

        # Logout from all devices
        TokenService.logout_all_devices(user)

        PasswordService._notify_password_changed(user)

        return user

    @staticmethod
    def _notify_password_changed(user):
        """
        Tell the user their password changed.

        The message is sent after the surrounding transaction commits.
        Delivery failures are ignored so a mail outage cannot undo
        a password that was already saved.
        """

        user_id = user.id

        def _send():
            account = User.objects.filter(pk=user_id).first()
            if account is None:
                return

            try:
                EmailService.send_email(
                    topic=EmailTopic.PASSWORD_CHANGED,
                    subject="Your password was changed",
                    recipient=account.email,
                    user=account,
                    html_template="emails/auth/password_changed.html",
                    text_template="emails/auth/password_changed.txt",
                    context={
                        "first_name": account.first_name,
                    },
                )
            except EmailDeliveryException:
                return

        transaction.on_commit(_send)
