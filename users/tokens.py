from django.contrib.auth.tokens import PasswordResetTokenGenerator

class EmailVarificationTokenGenration(PasswordResetTokenGenerator):
    pass

email_varificaion_token = EmailVarificationTokenGenration()