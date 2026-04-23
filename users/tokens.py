import six
from django.contrib.auth.tokens import PasswordResetTokenGenerator


class EmailVerificationTokenGenerator(PasswordResetTokenGenerator):
    """
    Token invalidates as soon as is_verified flips to True,
    so the same link cannot be reused.
    """

    def _make_hash_value(self, user, timestamp):
        return (
            six.text_type(user.pk)
            + six.text_type(timestamp)
            + six.text_type(user.is_verified)
        )


class PasswordResetToken(PasswordResetTokenGenerator):
    """
    Token invalidates after the password changes, preventing reuse.
    """

    def _make_hash_value(self, user, timestamp):
        return (
            six.text_type(user.pk)
            + six.text_type(timestamp)
            + six.text_type(user.password)
        )


email_verification_token = EmailVerificationTokenGenerator()
password_reset_token = PasswordResetToken()