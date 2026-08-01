from typing import Any, Dict, List, Optional
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException


class AppException(Exception):
    """Base application exception for custom domain errors."""
    def __init__(
        self,
        code: str,
        message: str,
        status_code: int = 400,
        details: Optional[List[Dict[str, Any]]] = None
    ):
        self.code = code
        self.message = message
        self.status_code = status_code
        self.details = details or []
        super().__init__(self.message)


class AuthenticationError(AppException):
    def __init__(self, message: str = "Authentication failed", details: Optional[List[Dict[str, Any]]] = None):
        super().__init__(
            code="AUTHENTICATION_FAILED",
            message=message,
            status_code=401,
            details=details
        )


class PermissionDeniedError(AppException):
    def __init__(self, message: str = "Insufficient permissions to access this resource"):
        super().__init__(
            code="PERMISSION_DENIED",
            message=message,
            status_code=403
        )


class NotFoundError(AppException):
    def __init__(self, resource_name: str, identifier: Any):
        super().__init__(
            code="RESOURCE_NOT_FOUND",
            message=f"{resource_name} with identifier '{identifier}' was not found.",
            status_code=404
        )


class ValidationError(AppException):
    def __init__(self, message: str = "Validation failed", details: Optional[List[Dict[str, Any]]] = None):
        super().__init__(
            code="VALIDATION_FAILED",
            message=message,
            status_code=422,
            details=details
        )


class SecurityError(AppException):
    def __init__(self, message: str = "Security policy violation"):
        super().__init__(
            code="SECURITY_VIOLATION",
            message=message,
            status_code=400
        )


def register_exception_handlers(app: FastAPI) -> None:

    """Registers exception handlers on the FastAPI app instance."""
    
    @app.exception_handler(AppException)
    async def app_exception_handler(request: Request, exc: AppException) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "success": False,
                "data": None,
                "message": exc.message,
                "meta": {
                    "code": exc.code,
                    "details": exc.details
                }
            }
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
        details = []
        for error in exc.errors():
            details.append({
                "field": ".".join(str(loc) for loc in error["loc"][1:]),
                "issue": error["msg"]
            })
        
        return JSONResponse(
            status_code=422,
            content={
                "success": False,
                "data": None,
                "message": "One or more properties did not pass validation.",
                "meta": {
                    "code": "VALIDATION_FAILED",
                    "details": details
                }
            }
        )

    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(request: Request, exc: StarletteHTTPException) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "success": False,
                "data": None,
                "message": exc.detail,
                "meta": {
                    "code": f"HTTP_{exc.status_code}"
                }
            }
        )

    @app.exception_handler(Exception)
    async def general_exception_handler(request: Request, exc: Exception) -> JSONResponse:
        # Hide internal traceback details in production
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "data": None,
                "message": "An unexpected server error occurred.",
                "meta": {
                    "code": "INTERNAL_SERVER_ERROR"
                }
            }
        )
