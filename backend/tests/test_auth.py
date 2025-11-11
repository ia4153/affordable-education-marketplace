from http import HTTPStatus

from app.extensions import db
from app.models import User, UserRole


def test_signup_creates_user_and_logs_in(client):
    payload = {
        "email": "student@example.com",
        "password": "secret123",
        "firstName": "Test",
        "lastName": "Student",
        "role": "student",
    }

    response = client.post("/auth/signup", json=payload)
    assert response.status_code == HTTPStatus.CREATED

    data = response.get_json()
    assert data["user"]["email"] == payload["email"]
    assert data["user"]["role"] == "student"

    user = User.query.filter_by(email=payload["email"]).first()
    assert user is not None
    assert user.role == UserRole.STUDENT


def test_login_requires_valid_credentials(client, db_session):
    user = User(
        email="teacher@example.com",
        first_name="Test",
        last_name="Teacher",
        role=UserRole.TEACHER,
    )
    user.set_password("correct-password")
    db_session.add(user)
    db_session.commit()

    bad_response = client.post(
        "/auth/login",
        json={"email": user.email, "password": "wrong"},
    )
    assert bad_response.status_code == HTTPStatus.UNAUTHORIZED

    good_response = client.post(
        "/auth/login",
        json={"email": user.email, "password": "correct-password"},
    )
    assert good_response.status_code == HTTPStatus.OK
    assert good_response.get_json()["user"]["email"] == user.email



