from typing import ClassVar


class DBMSException(Exception):
    code: ClassVar[str] = "DBMS_ERROR"
    status_code: ClassVar[int] = 400

    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


class ResourceNotFoundException(DBMSException):
    code = "RESOURCE_NOT_FOUND"
    status_code = 404


class ConflictException(DBMSException):
    code = "RESOURCE_CONFLICT"
    status_code = 409


class BusinessRuleException(DBMSException):
    code = "BUSINESS_RULE_VIOLATION"
    status_code = 422


class AuthenticationException(DBMSException):
    code = "AUTHENTICATION_REQUIRED"
    status_code = 401


class AuthorizationException(DBMSException):
    code = "ACCESS_FORBIDDEN"
    status_code = 403
