import pytest

from app.core.exceptions import RoomIsNotFoundError


@pytest.mark.asyncio
async def test_get_all(
        meeting_room_service,
        meeting_room_repository_mock,
        make_meeting_room,
        make_paginated_meeting_room_response,
        make_meeting_room_response
):
    first_room_id = 1
    second_room_id = 2
    total = 5
    limit = 2
    offset = 3

    meeting_rooms = [
        make_meeting_room(first_room_id),
        make_meeting_room(second_room_id)
    ]
    expected = make_paginated_meeting_room_response(
        items=[
            make_meeting_room_response(first_room_id),
            make_meeting_room_response(second_room_id)
        ],
        total=total,
        limit=limit,
        offset=offset
    )

    meeting_room_repository_mock.get_all.return_value = meeting_rooms
    meeting_room_repository_mock.count.return_value = total

    result = await meeting_room_service.get_all(limit, offset)

    assert result == expected
    meeting_room_repository_mock.get_all.assert_awaited_once_with(limit, offset)
    meeting_room_repository_mock.count.assert_awaited_once()


@pytest.mark.asyncio
async def test_get_by_id_returns_meeting_room(
        make_meeting_room,
        make_meeting_room_response,
        meeting_room_repository_mock,
        meeting_room_service
):
    meeting_room_id = 1

    meeting_room = make_meeting_room(meeting_room_id)
    meeting_room_response = make_meeting_room_response(meeting_room_id)
    meeting_room_repository_mock.get_by_id.return_value = meeting_room

    result = await meeting_room_service.get_by_id(meeting_room_id)

    assert result == meeting_room_response
    meeting_room_repository_mock.get_by_id.assert_awaited_once_with(meeting_room_id)


@pytest.mark.asyncio
async def test_get_by_id_raises_not_found_error(
        meeting_room_repository_mock,
        meeting_room_service
):
    meeting_room_id = 2

    meeting_room_repository_mock.get_by_id.return_value = None

    with pytest.raises(RoomIsNotFoundError):
        await meeting_room_service.get_by_id(meeting_room_id)

    meeting_room_repository_mock.get_by_id.assert_awaited_once_with(meeting_room_id)


@pytest.mark.asyncio
async def test_create_returns_meeting_room(
        make_meeting_room_create,
        make_meeting_room,
        make_meeting_room_response,
        meeting_room_service,
        meeting_room_repository_mock
):
    meeting_room_id = 3

    meeting_room = make_meeting_room(meeting_room_id)
    meeting_room_data = make_meeting_room_create()
    meeting_room_response = make_meeting_room_response(meeting_room_id)

    meeting_room_repository_mock.create.return_value = meeting_room

    result = await meeting_room_service.create(meeting_room_data)

    assert result == meeting_room_response

    meeting_room_repository_mock.create.assert_awaited_once_with(
        meeting_room_data.description
    )


@pytest.mark.asyncio
async def test_delete_raises_not_found_error(
        meeting_room_service,
        meeting_room_repository_mock
):
    meeting_room_id = 4

    meeting_room_repository_mock.get_by_id.return_value = None

    with pytest.raises(RoomIsNotFoundError):
        await meeting_room_service.delete(meeting_room_id)

    meeting_room_repository_mock.get_by_id.assert_awaited_once_with(
        meeting_room_id
    )
    meeting_room_repository_mock.delete.assert_not_awaited()


@pytest.mark.asyncio
async def test_delete_succeeds(
        meeting_room_service,
        meeting_room_repository_mock,
        make_meeting_room
):
    meeting_room_id = 5
    meeting_room = make_meeting_room(meeting_room_id)

    meeting_room_repository_mock.get_by_id.return_value = meeting_room

    result = await meeting_room_service.delete(meeting_room_id)

    assert result is True

    meeting_room_repository_mock.get_by_id.assert_awaited_once_with(meeting_room_id)
    meeting_room_repository_mock.delete.assert_awaited_once_with(meeting_room)


@pytest.mark.asyncio
async def test_update_raises_not_found_error(
        make_meeting_room_update,
        meeting_room_service,
        meeting_room_repository_mock
):
    meeting_room_id = 6
    meeting_room_data = make_meeting_room_update()

    meeting_room_repository_mock.get_by_id.return_value = None

    with pytest.raises(RoomIsNotFoundError):
        await meeting_room_service.update(meeting_room_id, meeting_room_data)

    meeting_room_repository_mock.get_by_id.assert_awaited_once_with(meeting_room_id)
    meeting_room_repository_mock.update.assert_not_awaited()


@pytest.mark.asyncio
async def test_update_succeeds(
        meeting_room_service,
        make_meeting_room,
        meeting_room_repository_mock,
        make_meeting_room_update,
        make_meeting_room_response
):
    meeting_room_id = 7
    description = "New description"
    meeting_room_data = make_meeting_room_update(description=description)

    meeting_room = make_meeting_room(meeting_room_id)

    updated_meeting_room = make_meeting_room(meeting_room_id, description=description)

    meeting_room_response = make_meeting_room_response(
        meeting_room_id,
        description=description
    )

    meeting_room_repository_mock.get_by_id.return_value = meeting_room
    meeting_room_repository_mock.update.return_value = updated_meeting_room

    result = await meeting_room_service.update(meeting_room_id, meeting_room_data)

    assert result == meeting_room_response

    meeting_room_repository_mock.get_by_id.assert_awaited_once_with(meeting_room_id)
    meeting_room_repository_mock.update.assert_awaited_once_with(meeting_room, description)


@pytest.mark.asyncio
async def test_exists_returns_true(
        meeting_room_service,
        meeting_room_repository_mock,
        make_meeting_room
):
    meeting_room_id = 8
    meeting_room = make_meeting_room(meeting_room_id)

    meeting_room_repository_mock.get_by_id.return_value = meeting_room

    result = await meeting_room_service.exists(meeting_room_id)

    assert result is True

    meeting_room_repository_mock.get_by_id.assert_awaited_once_with(meeting_room_id)


@pytest.mark.asyncio
async def test_exists_returns_false(
        meeting_room_service,
        meeting_room_repository_mock,
):
    meeting_room_id = 9

    meeting_room_repository_mock.get_by_id.return_value = None

    result = await meeting_room_service.exists(meeting_room_id)

    assert result is False

    meeting_room_repository_mock.get_by_id.assert_awaited_once_with(meeting_room_id)

