# src/api/exception_handlers.py
"""
Maps business exceptions to HTTP responses.
"""

from fastapi import Request, status
from fastapi.responses import JSONResponse

from src.exceptions import (
    EmailAlreadyExistsException,
    InvalidCredentialsException,
    ProjectNotFoundException,
    ServiceException,  # Base class that HAS message attribute
    UnauthorizedException,
    UserNotFoundException,
    ValidationException,
)


async def not_found_handler(request: Request, exc: ServiceException):
    """Handle all NotFoundException subclasses"""
    # exc is ServiceException which HAS message attribute
    return JSONResponse(status_code=status.HTTP_404_NOT_FOUND, content={"detail": exc.message})


async def validation_handler(request: Request, exc: ServiceException):
    """Handle validation errors"""
    return JSONResponse(status_code=status.HTTP_400_BAD_REQUEST, content={"detail": exc.message})


async def unauthorized_handler(request: Request, exc: ServiceException):
    """Handle authorization errors"""
    return JSONResponse(status_code=status.HTTP_403_FORBIDDEN, content={"detail": exc.message})


async def authentication_handler(request: Request, exc: ServiceException):
    """Handle authentication errors"""
    return JSONResponse(status_code=status.HTTP_401_UNAUTHORIZED, content={"detail": exc.message})


# Map exceptions to handlers
EXCEPTION_HANDLERS = {
    UserNotFoundException: not_found_handler,
    ProjectNotFoundException: not_found_handler,
    EmailAlreadyExistsException: validation_handler,
    ValidationException: validation_handler,
    UnauthorizedException: unauthorized_handler,
    InvalidCredentialsException: authentication_handler,
}
