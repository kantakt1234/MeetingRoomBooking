import pytest

from app.core.exceptions import LoginIsAlreadyTakenError, UserIsNotFoundError, InvalidCredentialsError


@pytest.mark.asyncio
async def test_register_raises_login_is_taken_error(
        user_service,
        user_repository_mock,
        make_user,
        make_user_register,
        get_password_hash_mock
):
    user_id = 3
    login = "Cool login"

    user_register = make_user_register(login=login)

    existing_user = make_user(user_id, login=login)

    user_repository_mock.get_by_login.return_value = existing_user

    with pytest.raises(LoginIsAlreadyTakenError):
        await user_service.register(user_register)

    user_repository_mock.get_by_login.assert_awaited_once_with(login)
    get_password_hash_mock.assert_not_called()
    user_repository_mock.create.assert_not_awaited()


@pytest.mark.asyncio
async def test_register_succeeds(
        make_user_register,
        user_repository_mock,
        make_user_response,
        get_password_hash_mock,
        user_service,
        make_user,
):
    user_id = 1
    login = "login"
    password = "password"
    password_hash = "hashed_password"
    user_register = make_user_register(login=login, password=password)

    user_response = make_user_response(user_id, login=login)

    user = make_user(
        user_id,
        login=login,
        password_hash=password_hash
    )

    user_repository_mock.get_by_login.return_value = None
    user_repository_mock.create.return_value = user
    get_password_hash_mock.return_value = password_hash

    result = await user_service.register(user_register)

    assert result == user_response

    user_repository_mock.get_by_login.assert_awaited_once_with(login)
    get_password_hash_mock.assert_called_once_with(password)
    user_repository_mock.create.assert_awaited_once_with(password_hash, user_register)


@pytest.mark.asyncio
async def test_get_by_login_raises_not_found_error(
        user_service,
        user_repository_mock
):
    login = "user login"

    user_repository_mock.get_by_login.return_value = None

    with pytest.raises(UserIsNotFoundError):
        await user_service.get_by_login(login)

    user_repository_mock.get_by_login.assert_awaited_once_with(login)


@pytest.mark.asyncio
async def test_get_by_login_returns_user(
        user_service,
        user_repository_mock,
        make_user_response,
        make_user
):
    user_id = 1
    login = "user_login"

    user_response = make_user_response(user_id, login=login)
    user = make_user(user_id, login=login)

    user_repository_mock.get_by_login.return_value = user

    result = await user_service.get_by_login(login)

    assert result == user_response
    user_repository_mock.get_by_login.assert_awaited_once_with(login)


@pytest.mark.asyncio
async def test_auth_raises_invalid_credentials_when_user_not_found(
        user_service,
        user_repository_mock,
        make_user_credentials,
        create_access_token_mock,
        verify_password_mock
):
    login = "login"
    user_data = make_user_credentials(login=login)

    user_repository_mock.get_by_login.return_value = None

    with pytest.raises(InvalidCredentialsError):
        await user_service.auth(user_data)

    user_repository_mock.get_by_login.assert_awaited_once_with(login)
    verify_password_mock.assert_not_called()
    create_access_token_mock.assert_not_called()


@pytest.mark.asyncio
async def test_auth_raises_invalid_credentials_when_password_invalid(
        user_service,
        user_repository_mock,
        make_user_credentials,
        make_user,
        verify_password_mock,
        create_access_token_mock
):
    user_id = 1
    login = "login"
    plain_password = "password"
    hashed_password = "hashed_password"

    user_data = make_user_credentials(login=login, password=plain_password)
    user = make_user(user_id, login=login, password_hash=hashed_password)

    user_repository_mock.get_by_login.return_value = user
    verify_password_mock.return_value = False

    with pytest.raises(InvalidCredentialsError):
        await user_service.auth(user_data)

    user_repository_mock.get_by_login.assert_awaited_once_with(login)
    verify_password_mock.assert_called_once_with(
        plain_password=plain_password,
        hashed_password=hashed_password
    )
    create_access_token_mock.assert_not_called()


@pytest.mark.asyncio
async def test_auth_returns_access_token(
        user_service,
        verify_password_mock,
        create_access_token_mock,
        make_user_credentials,
        make_user,
        user_repository_mock
):
    user_id = 1
    login = "login"
    plain_password = "password"
    hashed_password = "hashed_password"
    access_token_data = {"sub": str(user_id)}
    access_token = (
        "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9."
        "eyJzdWIiOiIxIiwiZXhwIjoxNzk4NzYxNjAwfQ."
        "ljrmsvuAb-DVCOFMpKuC5kRmDmegmUMhOQiXHQHU9JY"
    )

    user_data = make_user_credentials(login=login, password=plain_password)
    user = make_user(user_id, login=login, password_hash=hashed_password)

    user_repository_mock.get_by_login.return_value = user
    verify_password_mock.return_value = True
    create_access_token_mock.return_value = access_token

    result = await user_service.auth(user_data)

    assert result == access_token

    user_repository_mock.get_by_login.assert_awaited_once_with(login)
    verify_password_mock.assert_called_once_with(
        plain_password=plain_password,
        hashed_password=hashed_password
    )
    create_access_token_mock.assert_called_once_with(access_token_data)
