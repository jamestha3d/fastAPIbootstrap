from src.auth.schemas import UserCreateModel
version = "v1"
auth_prefix = f"/api/{version}/auth"

def test_user_creation(fake_session, fake_user_service, test_client):
    signup_data = {
            "email": "test@example.com",
            "password": "testpassword",
            "first_name": "Test",
            "last_name": "User",
            "username": "testuser",
        }
    response = test_client.post(
        url=f"{auth_prefix}/signup",
        json=signup_data
    )

    user_data = UserCreateModel(**signup_data)

    assert fake_user_service.user_exists_called_once()

    # fake user exist service mocks the actual user_exists function from the user service which takes email and session as arguments. which we are testing here.
    assert fake_user_service.user_exists_called_once_with(signup_data['email'], fake_session)

    assert fake_user_service.create_user_called_once_with()
    assert fake_user_service.create_user_called_once_with(user_data, fake_session) 
