import pytest

from app.core.exceptions import BookingIsNotFoundError, RoomIsNotFoundError, RoomIsBookedError, ForbiddenError


@pytest.mark.asyncio
async def test_get_all(
        booking_service,
        booking_repository_mock,
        make_booking,
        make_paginated_booking_response,
        make_booking_response,
):
    first_booking_id = 4
    first_user_id = 1
    first_meeting_room_id = 1
    second_booking_id = 5
    second_user_id = 3
    second_meeting_room_id = 4
    total = 5
    limit = 2
    offset = 3

    bookings = [
        make_booking(first_booking_id, first_user_id, first_meeting_room_id),
        make_booking(second_booking_id, second_user_id, second_meeting_room_id)
    ]
    expected = make_paginated_booking_response(
        items=[
            make_booking_response(first_booking_id, first_user_id, first_meeting_room_id),
            make_booking_response(second_booking_id, second_user_id, second_meeting_room_id),
        ],
        total=total,
        limit=limit,
        offset=offset
    )

    booking_repository_mock.get_all.return_value = bookings
    booking_repository_mock.count.return_value = total

    result = await booking_service.get_all(limit, offset)

    assert result == expected
    booking_repository_mock.get_all.assert_awaited_once_with(limit, offset)
    booking_repository_mock.count.assert_awaited_once()


@pytest.mark.asyncio
async def test_get_by_id_returns_booking(
        booking_service,
        booking_repository_mock,
        make_booking,
        make_booking_response,
):
    booking_id = 4
    user_id = 1
    meeting_room_id = 1

    booking = make_booking(booking_id, user_id, meeting_room_id)
    booking_response = make_booking_response(booking_id, user_id, meeting_room_id)
    booking_repository_mock.get_by_id.return_value = booking

    result = await booking_service.get_by_id(booking_id)

    assert result == booking_response
    booking_repository_mock.get_by_id.assert_awaited_once_with(booking_id)


@pytest.mark.asyncio
async def test_get_by_id_raises_not_found_error(booking_service, booking_repository_mock):
    booking_id = 10

    booking_repository_mock.get_by_id.return_value = None

    with pytest.raises(BookingIsNotFoundError):
        await booking_service.get_by_id(booking_id)

    booking_repository_mock.get_by_id.assert_awaited_once_with(booking_id)


@pytest.mark.asyncio
async def test_create_raises_room_not_found_error(
        booking_service,
        meeting_room_service_mock,
        booking_repository_mock,
        make_booking_create,
        make_user,
):
    meeting_room_id = 2
    user_id = 1
    is_admin = False
    booking_data = make_booking_create(meeting_room_id)
    current_user = make_user(user_id, is_admin=is_admin)

    meeting_room_service_mock.exists.return_value = False

    with pytest.raises(RoomIsNotFoundError):
        await booking_service.create(booking_data, current_user)
    meeting_room_service_mock.exists.assert_awaited_once_with(meeting_room_id)
    booking_repository_mock.get_overlapping.assert_not_awaited()
    booking_repository_mock.create.assert_not_awaited()


@pytest.mark.asyncio
async def test_create_raises_room_is_booked_error(
        booking_service,
        meeting_room_service_mock,
        booking_repository_mock,
        make_booking_create,
        make_user,
        make_booking,
        time_range
):
    overlapping_booking_id = 1
    overlapping_user_id = 5

    user_id = 1
    is_admin = False
    meeting_room_id = 2
    start_at, end_at = time_range

    booking_data = make_booking_create(meeting_room_id, start_at, end_at)
    current_user = make_user(user_id, is_admin=is_admin)
    overlapping = [make_booking(overlapping_booking_id, overlapping_user_id, meeting_room_id, start_at, end_at)]

    meeting_room_service_mock.exists.return_value = True
    booking_repository_mock.get_overlapping.return_value = overlapping

    with pytest.raises(RoomIsBookedError):
        await booking_service.create(booking_data, current_user)
    meeting_room_service_mock.exists.assert_awaited_once_with(meeting_room_id)
    booking_repository_mock.get_overlapping.assert_awaited_once_with(meeting_room_id, start_at, end_at)
    booking_repository_mock.create.assert_not_awaited()


@pytest.mark.asyncio
async def test_create_returns_booking(
        booking_service,
        meeting_room_service_mock,
        booking_repository_mock,
        make_booking_create,
        make_user,
        make_booking,
        make_booking_response,
        time_range
):
    booking_id = 1
    user_id = 1
    is_admin = False
    meeting_room_id = 2
    start_at, end_at = time_range

    booking_data = make_booking_create(meeting_room_id, start_at, end_at)
    current_user = make_user(user_id, is_admin=is_admin)

    meeting_room_service_mock.exists.return_value = True
    booking_repository_mock.get_overlapping.return_value = []
    booking_repository_mock.create.return_value = make_booking(
        booking_id,
        user_id,
        meeting_room_id,
        start_at,
        end_at
    )

    result = await booking_service.create(booking_data, current_user)

    assert result == make_booking_response(
        booking_id,
        user_id,
        meeting_room_id,
        start_at,
        end_at
    )
    meeting_room_service_mock.exists.assert_awaited_once_with(meeting_room_id)
    booking_repository_mock.get_overlapping.assert_awaited_once_with(meeting_room_id, start_at, end_at)
    booking_repository_mock.create.assert_awaited_once_with(
        user_id, meeting_room_id,
        start_at, end_at
    )


@pytest.mark.asyncio
async def test_delete_raises_not_found_error(
        booking_service,
        booking_repository_mock,
        make_user
):
    booking_id = 1
    user_id = 1
    is_admin = False

    current_user = make_user(user_id, is_admin=is_admin)

    booking_repository_mock.get_by_id.return_value = None

    with pytest.raises(BookingIsNotFoundError):
        await booking_service.delete(booking_id, current_user)

    booking_repository_mock.get_by_id.assert_awaited_once_with(booking_id)
    booking_repository_mock.delete.assert_not_awaited()


@pytest.mark.asyncio
async def test_delete_by_other_user_raises_forbidden_error(
        booking_service,
        booking_repository_mock,
        make_user,
        make_booking
):

    booking_id = 1
    user_id = 1
    owner_id = 2
    meeting_room_id = 1
    is_admin = False

    other_user = make_user(user_id, is_admin=is_admin)

    booking_repository_mock.get_by_id.return_value = make_booking(
        booking_id,
        owner_id,
        meeting_room_id
    )

    with pytest.raises(ForbiddenError):
        await booking_service.delete(booking_id, other_user)

    booking_repository_mock.get_by_id.assert_awaited_once_with(booking_id)
    booking_repository_mock.delete.assert_not_awaited()


@pytest.mark.asyncio
async def test_delete_by_admin_succeeds(
        booking_service,
        booking_repository_mock,
        make_user,
        make_booking
):
    booking_id = 1
    admin_id = 1
    owner_id = 2
    meeting_room_id = 1
    is_admin = True

    admin_user = make_user(admin_id, is_admin=is_admin)
    booking = make_booking(
        booking_id,
        owner_id,
        meeting_room_id
    )

    booking_repository_mock.get_by_id.return_value = booking

    result = await booking_service.delete(booking_id, admin_user)

    assert result is True
    booking_repository_mock.get_by_id.assert_awaited_once_with(booking_id)
    booking_repository_mock.delete.assert_awaited_once_with(booking)


@pytest.mark.asyncio
async def test_delete_by_owner_succeeds(
        booking_service,
        booking_repository_mock,
        make_user,
        make_booking
):

    booking_id = 1
    owner_id = 1
    meeting_room_id = 1
    is_admin = False

    owner_user = make_user(owner_id, is_admin=is_admin)
    booking = make_booking(
        booking_id,
        owner_id,
        meeting_room_id
    )

    booking_repository_mock.get_by_id.return_value = booking

    result = await booking_service.delete(booking_id, owner_user)

    assert result is True
    booking_repository_mock.get_by_id.assert_awaited_once_with(booking_id)
    booking_repository_mock.delete.assert_awaited_once_with(booking)


@pytest.mark.asyncio
async def test_update_raises_not_found_error(
        booking_service,
        meeting_room_service_mock,
        booking_repository_mock,
        make_user,
        make_booking_update
):

    booking_id = 1
    user_id = 1
    meeting_room_id = 1
    is_admin = False

    current_user = make_user(user_id, is_admin=is_admin)
    booking_data = make_booking_update(meeting_room_id)

    booking_repository_mock.get_by_id.return_value = None

    with pytest.raises(BookingIsNotFoundError):
        await booking_service.update(booking_id, booking_data, current_user)

    booking_repository_mock.get_by_id.assert_awaited_once_with(booking_id)
    meeting_room_service_mock.exists.assert_not_awaited()
    booking_repository_mock.get_overlapping.assert_not_awaited()
    booking_repository_mock.update.assert_not_awaited()


@pytest.mark.asyncio
async def test_update_raises_room_not_found_error(
        booking_service,
        meeting_room_service_mock,
        booking_repository_mock,
        make_user,
        make_booking_update,
        make_booking
):

    booking_id = 1
    user_id = 1
    not_exists_meeting_room_id = 2
    meeting_room_id = 1
    is_admin = False

    current_user = make_user(user_id, is_admin=is_admin)
    booking_data = make_booking_update(not_exists_meeting_room_id)
    booking = make_booking(
        booking_id,
        user_id,
        meeting_room_id
    )

    booking_repository_mock.get_by_id.return_value = booking
    meeting_room_service_mock.exists.return_value = False

    with pytest.raises(RoomIsNotFoundError):
        await booking_service.update(booking_id, booking_data, current_user)

    booking_repository_mock.get_by_id.assert_awaited_once_with(booking_id)
    meeting_room_service_mock.exists.assert_awaited_once_with(not_exists_meeting_room_id)
    booking_repository_mock.get_overlapping.assert_not_awaited()
    booking_repository_mock.update.assert_not_awaited()


@pytest.mark.asyncio
async def test_update_by_other_user_raises_forbidden_error(
        booking_service,
        meeting_room_service_mock,
        booking_repository_mock,
        make_user,
        make_booking_update,
        make_booking
):

    booking_id = 1
    user_id = 1
    owner_id = 2
    meeting_room_id = 1
    is_admin = False

    current_user = make_user(user_id, is_admin=is_admin)
    booking_data = make_booking_update(meeting_room_id)
    booking = make_booking(
        booking_id,
        owner_id,
        meeting_room_id
    )

    booking_repository_mock.get_by_id.return_value = booking
    meeting_room_service_mock.exists.return_value = True

    with pytest.raises(ForbiddenError):
        await booking_service.update(booking_id, booking_data, current_user)

    booking_repository_mock.get_by_id.assert_awaited_once_with(booking_id)
    meeting_room_service_mock.exists.assert_awaited_once_with(meeting_room_id)
    booking_repository_mock.get_overlapping.assert_not_awaited()
    booking_repository_mock.update.assert_not_awaited()


@pytest.mark.asyncio
async def test_update_by_owner_succeeds(
        booking_service,
        meeting_room_service_mock,
        booking_repository_mock,
        make_user,
        make_booking_update,
        make_booking,
        time_range,
        make_booking_response
):
    booking_id = 1
    user_id = 1
    meeting_room_id = 1
    is_admin = False

    start_at, end_at = time_range
    current_user = make_user(user_id, is_admin=is_admin)
    booking_data = make_booking_update(meeting_room_id, start_at, end_at)
    booking = make_booking(
        booking_id,
        user_id,
        meeting_room_id
    )
    updated_booking = make_booking(
        booking_id,
        user_id,
        meeting_room_id,
        start_at,
        end_at
    )
    response_booking = make_booking_response(
        booking_id,
        user_id,
        meeting_room_id,
        start_at,
        end_at
    )

    booking_repository_mock.get_by_id.return_value = booking
    meeting_room_service_mock.exists.return_value = True
    booking_repository_mock.get_overlapping.return_value = []
    booking_repository_mock.update.return_value = updated_booking

    result = await booking_service.update(booking_id, booking_data, current_user)

    assert result == response_booking
    booking_repository_mock.get_by_id.assert_awaited_once_with(booking_id)
    meeting_room_service_mock.exists.assert_awaited_once_with(meeting_room_id)
    booking_repository_mock.get_overlapping.assert_awaited_once_with(
        meeting_room_id, start_at, end_at, booking_id
    )
    booking_repository_mock.update.assert_awaited_once_with(booking, meeting_room_id, start_at, end_at)


@pytest.mark.asyncio
async def test_update_by_admin_succeeds(
        booking_service,
        meeting_room_service_mock,
        booking_repository_mock,
        make_user,
        make_booking_update,
        make_booking,
        time_range,
        make_booking_response
):
    booking_id = 1
    admin_id = 1
    owner_id = 2
    meeting_room_id = 1
    is_admin = True

    start_at, end_at = time_range
    current_user = make_user(admin_id, is_admin=is_admin)
    booking_data = make_booking_update(meeting_room_id, start_at, end_at)
    booking = make_booking(
        booking_id,
        owner_id,
        meeting_room_id
    )
    updated_booking = make_booking(
        booking_id,
        owner_id,
        meeting_room_id,
        start_at,
        end_at
    )
    response_booking = make_booking_response(
        booking_id,
        owner_id,
        meeting_room_id,
        start_at,
        end_at
    )

    booking_repository_mock.get_by_id.return_value = booking
    meeting_room_service_mock.exists.return_value = True
    booking_repository_mock.get_overlapping.return_value = []
    booking_repository_mock.update.return_value = updated_booking

    result = await booking_service.update(booking_id, booking_data, current_user)

    assert result == response_booking
    booking_repository_mock.get_by_id.assert_awaited_once_with(booking_id)
    meeting_room_service_mock.exists.assert_awaited_once_with(meeting_room_id)
    booking_repository_mock.get_overlapping.assert_awaited_once_with(
        meeting_room_id, start_at, end_at, booking_id
    )
    booking_repository_mock.update.assert_awaited_once_with(booking, meeting_room_id, start_at, end_at)


@pytest.mark.asyncio
async def test_update_raises_room_is_booked_error(
        booking_service,
        meeting_room_service_mock,
        booking_repository_mock,
        make_user,
        make_booking_update,
        make_booking,
        time_range
):

    booking_id = 1
    overlapping_id = 2
    user_id = 1
    overlapping_user_id = 2
    meeting_room_id = 1
    is_admin = False

    start_at, end_at = time_range

    current_user = make_user(user_id, is_admin=is_admin)
    booking_data = make_booking_update(meeting_room_id, start_at, end_at)
    booking = make_booking(
        booking_id,
        user_id,
        meeting_room_id
    )
    overlapping = make_booking(
        overlapping_id,
        overlapping_user_id,
        meeting_room_id,
        start_at,
        end_at
    )

    booking_repository_mock.get_by_id.return_value = booking
    meeting_room_service_mock.exists.return_value = True
    booking_repository_mock.get_overlapping.return_value = [overlapping]

    with pytest.raises(RoomIsBookedError):
        await booking_service.update(booking_id, booking_data, current_user)

    booking_repository_mock.get_by_id.assert_awaited_once_with(booking_id)
    meeting_room_service_mock.exists.assert_awaited_once_with(meeting_room_id)
    booking_repository_mock.get_overlapping.assert_awaited_once_with(
        meeting_room_id, start_at, end_at, booking_id
    )
    booking_repository_mock.update.assert_not_awaited()


