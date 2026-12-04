class EmailTopic:
    EMAIL_VERIFICATION = "email_verification"
    PASSWORD_RESET = "password_reset"
    LOGIN_ALERT = "login_alert"
    PASSWORD_CHANGED = "password_changed"

    @classmethod
    def values(cls):
        return {
            cls.EMAIL_VERIFICATION,
            cls.PASSWORD_RESET,
            cls.LOGIN_ALERT,
            cls.PASSWORD_CHANGED,
        }
