import datetime
from typing import Callable

import pytest

from unittest.mock import AsyncMock

from app.models import Booking, User
from app.repositories.booking import BookingRepository
from app.schemas.booking import BookingResponseSchema, PaginatedBookingResponseSchema, BookingCreateSchema, \
    BookingUpdateSchema
from app.services.booking import BookingService
from app.services.meeting_room import MeetingRoomService




@pytest.fixture
def booking_repository_mock():
    return AsyncMock(spec=BookingRepository)


@pytest.fixture
def meeting_room_service_mock():
    return AsyncMock(spec=MeetingRoomService)


@pytest.fixture
def booking_service(booking_repository_mock, meeting_room_service_mock):
    return BookingService(booking_repository_mock, meeting_room_service_mock)


@pytest.fixture
def time_range():
    start_at = (datetime.datetime.now(datetime.timezone.utc)
                + datetime.timedelta(days=1)).replace(second=0, microsecond=0)
    return start_at, start_at + datetime.timedelta(hours=1)


@pytest.fixture
def make_paginated_booking_response() -> Callable[..., PaginatedBookingResponseSchema]:
    def _make_paginated_booking_response(
            items: list[BookingResponseSchema],
            total: int,
            limit: int,
            offset: int
    ) -> PaginatedBookingResponseSchema:

        return PaginatedBookingResponseSchema(items=items, total=total, limit=limit, offset=offset)

    return _make_paginated_booking_response


@pytest.fixture
def make_booking_response() -> Callable[..., BookingResponseSchema]:
    def _make_booking_response(
            id: int,
            user_id: int,
            meeting_room_id: int,
            start_at: datetime.datetime = datetime.datetime(
                2000, 10, 25, 2, 0,
                tzinfo=datetime.timezone.utc
            ),
            end_at: datetime.datetime = datetime.datetime(
                2000, 10, 25, 3, 0,
                tzinfo=datetime.timezone.utc
            )
    ) -> BookingResponseSchema:

        return BookingResponseSchema(
            id=id,
            user_id=user_id,
            meeting_room_id=meeting_room_id,
            start_at=start_at,
            end_at=end_at
        )

    return _make_booking_response


@pytest.fixture
def make_booking() -> Callable[..., Booking]:
    def _make_booking(
            id: int,
            user_id: int,
            meeting_room_id: int,
            start_at: datetime.datetime = datetime.datetime(
                2000, 10, 25, 2, 0,
                tzinfo=datetime.timezone.utc
            ),
            end_at: datetime.datetime = datetime.datetime(
                2000, 10, 25, 3, 0,
                tzinfo=datetime.timezone.utc
            )
    ) -> Booking:

        return Booking(
                id=id,
                user_id=user_id,
                meeting_room_id=meeting_room_id,
                start_at=start_at,
                end_at=end_at
        )

    return _make_booking


@pytest.fixture
def make_booking_create() -> Callable[..., BookingCreateSchema]:
    def _make_booking_create(
            meeting_room_id: int,
            start_at: datetime.datetime = None,
            end_at: datetime.datetime = None
    ) -> BookingCreateSchema:
        if start_at is None:
            start_at = (datetime.datetime.now(datetime.timezone.utc) +
                        datetime.timedelta(days=1)).replace(second=0, microsecond=0)
        if end_at is None:
            end_at = start_at + datetime.timedelta(hours=1)

        return BookingCreateSchema(
            meeting_room_id=meeting_room_id,
            start_at=start_at,
            end_at=end_at
        )

    return _make_booking_create


@pytest.fixture
def make_booking_update() -> Callable[..., BookingUpdateSchema]:
    def _make_booking_update(
            meeting_room_id: int,
            start_at: datetime.datetime = None,
            end_at: datetime.datetime = None
    ) -> BookingUpdateSchema:
        if start_at is None:
            start_at = (datetime.datetime.now(datetime.timezone.utc) +
                        datetime.timedelta(days=1)).replace(second=0, microsecond=0)
        if end_at is None:
            end_at = start_at + datetime.timedelta(hours=1)

        return BookingUpdateSchema(
            meeting_room_id=meeting_room_id,
            start_at=start_at,
            end_at=end_at
        )

    return _make_booking_update


@pytest.fixture
def make_user() -> Callable[..., User]:
    def _make_user(
            id: int,
            is_admin: bool,
    ) -> User:

        return User(
            id=id,
            name="user_name",
            is_admin=is_admin,
            login="user_login",
            password_hash="user_password_hash"
        )

    return _make_user