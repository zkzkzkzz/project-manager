# src/exceptions.py
"""
Custom exceptions for business logic.
These replace HTTPException in services.
"""


class ServiceException(Exception):
    """Base exception for all service layer exceptions"""

    def __init__(self, message: str = "Service error occurred"):
        self.message = message
        super().__init__(self.message)


class NotFoundException(ServiceException):
    """Base for all not found exceptions"""

    pass


class ValidationException(ServiceException):
    """Base for validation errors"""

    pass


class AuthenticationException(ServiceException):
    """Authentication failed"""

    pass


# Specific exceptions
class UserNotFoundException(NotFoundException):
    def __init__(self, user_id: str | int):
        super().__init__(f"User {user_id} not found")


class ProjectNotFoundException(NotFoundException):
    def __init__(self, project_id: int):
        super().__init__(f"Project {project_id} not found")


class DocumentNotFoundException(NotFoundException):
    def __init__(self, document_id: int):
        super().__init__(f"Document {document_id} not found")


class EmailAlreadyExistsException(ValidationException):
    def __init__(self, email: str):
        super().__init__(f"Email {email} already registered")


class InvalidCredentialsException(AuthenticationException):
    def __init__(self):
        super().__init__("Invalid username or password")


class UnauthorizedException(ServiceException):
    def __init__(self, message: str = "Not authorized to perform this action"):
        super().__init__(message)
