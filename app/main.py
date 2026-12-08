from fastapi import FastAPI, status, Request
from starlette.responses import JSONResponse

from app.routers.booking import booking_router
from app.routers.meeting_room import meeting_room_router
from app.routers.user import user_router
from app.core.exceptions import (RoomIsNotFoundError, RoomIsBookedError,
                                 BookingIsNotFoundError, ForbiddenError,
                                 InvalidCredentialsError, LoginIsAlreadyTakenError,
                                 UserIsNotFoundError, InvalidTokenError,
                                 TokenIsExpiredError, InvalidTokenPayloadError,
                                 NotEnoughRightsError, TokenNotFoundError, AppError)


app = FastAPI()

app.include_router(meeting_room_router)
app.include_router(user_router)
app.include_router(booking_router)


@app.get("/")
async def root():
    return {"message": "Meeting Room Booking Api", "version": "1.0.0"}


@app.exception_handler(AppError)
def app_error_handler(request: Request, exc: AppError) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail}
    )
