class AppError(Exception):
    status_code: int = 500
    detail: str = "Internal server error"


class RoomIsNotFoundError(AppError):
    status_code: int = 404
    detail: str = "Room is not found"


class RoomIsBookedError(AppError):
    status_code: int = 409
    detail: str = "Room is already booked on this time"


class BookingIsNotFoundError(AppError):
    status_code: int = 404
    detail: str = "Booking is not found"


class ForbiddenError(AppError):
    status_code: int = 403
    detail: str = "Forbidden"


class LoginIsAlreadyTakenError(AppError):
    status_code: int = 409
    detail: str = "Login is already taken"


class InvalidCredentialsError(AppError):
    status_code: int = 401
    detail: str = "Invalid credentials"


class UserIsNotFoundError(AppError):
    status_code: int = 404
    detail: str = "User is not found"


class InvalidTokenError(AppError):
    status_code: int = 401
    detail: str = "Invalid token"


class TokenIsExpiredError(AppError):
    status_code: int = 401
    detail: str = "Token is expired"


class InvalidTokenPayloadError(AppError):
    status_code: int = 401
    detail: str = "Invalid token payload"


class NotEnoughRightsError(AppError):
    status_code: int = 403
    detail: str = "Not enough rights"


class TokenNotFoundError(AppError):
    status_code: int = 401
    detail: str = "Token not found"