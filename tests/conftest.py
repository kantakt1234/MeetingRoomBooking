import datetime
from typing import Callable

import pytest

from unittest.mock import AsyncMock, Mock

from app.models import Booking, User, MeetingRoom
from app.repositories.booking import BookingRepository
from app.repositories.meeting_room import MeetingRoomRepository
from app.repositories.user import UserRepository
from app.schemas.booking import BookingResponseSchema, PaginatedBookingResponseSchema, BookingCreateSchema, \
    BookingUpdateSchema
from app.schemas.meeting_room import PaginatedMeetingRoomResponseSchema, MeetingRoomResponseSchema, \
    MeetingRoomCreateSchema, MeetingRoomUpdateSchema
from app.schemas.user import UserRegisterSchema, UserResponseSchema, UserCredentialsSchema
from app.services.booking import BookingService
from app.services.meeting_room import MeetingRoomService
from app.services.user import UserService


@pytest.fixture
def booking_repository_mock():
    return AsyncMock(spec=BookingRepository)


@pytest.fixture
def meeting_room_repository_mock():
    return AsyncMock(spec=MeetingRoomRepository)


@pytest.fixture
def meeting_room_service_mock():
    return AsyncMock(spec=MeetingRoomService)


@pytest.fixture
def user_repository_mock():
    return AsyncMock(spec=UserRepository)


@pytest.fixture
def booking_service(booking_repository_mock, meeting_room_service_mock):
    return BookingService(booking_repository_mock, meeting_room_service_mock)


@pytest.fixture
def meeting_room_service(meeting_room_repository_mock):
    return MeetingRoomService(meeting_room_repository_mock)


@pytest.fixture
def user_service(user_repository_mock):
    return UserService(user_repository_mock)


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
def make_paginated_meeting_room_response() -> Callable[..., PaginatedMeetingRoomResponseSchema]:
    def _make_paginated_meeting_room_response(
            items: list[MeetingRoomResponseSchema],
            total: int,
            limit: int,
            offset: int
    ) -> PaginatedMeetingRoomResponseSchema:

        return PaginatedMeetingRoomResponseSchema(items=items, total=total, limit=limit, offset=offset)

    return _make_paginated_meeting_room_response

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
def make_meeting_room_response() -> Callable[..., MeetingRoomResponseSchema]:
    def _make_meeting_room_response(
            id: int,
            description: str = "Test description"
    ) -> MeetingRoomResponseSchema:

        return MeetingRoomResponseSchema(
            id=id,
            description=description
        )

    return _make_meeting_room_response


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
def make_meeting_room() -> Callable[..., MeetingRoom]:
    def _make_meeting_room(
            id: int,
            description: str = "Test description"
    ) -> MeetingRoom:

        return MeetingRoom(
            id=id,
            description=description
        )
    return _make_meeting_room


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
def make_meeting_room_create() -> Callable[..., MeetingRoomCreateSchema]:
    def _make_meeting_room_create(
            description: str = "Test description"
    ) -> MeetingRoomCreateSchema:

        return MeetingRoomCreateSchema(
            description=description
        )

    return _make_meeting_room_create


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
def make_meeting_room_update() -> Callable[..., MeetingRoomUpdateSchema]:

    def _make_meeting_room_update(
            description: str = "Test description"
    ) -> MeetingRoomUpdateSchema:

        return MeetingRoomUpdateSchema(description=description)

    return _make_meeting_room_update

@pytest.fixture
def make_user() -> Callable[..., User]:
    def _make_user(
            id: int,
            name: str = "John Doe",
            is_admin: bool = False,
            login: str = "login",
            password_hash: str = "hashed_password"
    ) -> User:

        return User(
            id=id,
            name=name,
            is_admin=is_admin,
            login=login,
            password_hash=password_hash
        )

    return _make_user


@pytest.fixture
def make_user_register() -> Callable[..., UserRegisterSchema]:

    def _make_user_register(
            name: str = "John Doe",
            login: str = "login",
            password: str = "password"
    ) -> UserRegisterSchema:

        return UserRegisterSchema(
            name=name,
            login=login,
            password=password
        )

    return _make_user_register


@pytest.fixture
def get_password_hash_mock(monkeypatch):
    mock = Mock(return_value="hashed_password")
    monkeypatch.setattr("app.services.user.get_password_hash", mock)
    return mock


@pytest.fixture
def verify_password_mock(monkeypatch):
    mock = Mock()
    monkeypatch.setattr("app.services.user.verify_password", mock)
    return mock


@pytest.fixture
def create_access_token_mock(monkeypatch):
    mock = Mock()
    monkeypatch.setattr("app.services.user.create_access_token", mock)
    return mock


@pytest.fixture
def make_user_response() -> Callable[..., UserResponseSchema]:

    def _make_user_response(
            id: int,
            name: str = "John Doe",
            login: str = "login"
    ) -> UserResponseSchema:

        return UserResponseSchema(
            id=id, name=name, login=login
        )

    return _make_user_response


@pytest.fixture
def make_user_credentials() -> Callable[..., UserCredentialsSchema]:

    def _make_user_credentials(
            login: str = "login",
            password: str = "password"
    ) -> UserCredentialsSchema:

        return UserCredentialsSchema(login=login, password=password)

    return _make_user_credentials