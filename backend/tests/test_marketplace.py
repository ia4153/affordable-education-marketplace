from http import HTTPStatus

from app.extensions import db
from app.models import Inquiry, TeacherProfile, User, UserRole


def create_teacher(session, *, email="teacher@example.com", subjects="Math, Physics"):
    user = User(
        email=email,
        first_name="Jane",
        last_name="Doe",
        role=UserRole.TEACHER,
    )
    user.set_password("password123")
    profile = TeacherProfile(
        biography="Experienced instructor.",
        subjects=subjects,
        hourly_rate=40,
        available_online=True,
        experience_years=5,
    )
    user.teacher_profile = profile
    session.add(user)
    session.commit()
    session.refresh(profile)
    return user, profile


def create_student(session, *, email="student@example.com"):
    student = User(
        email=email,
        first_name="John",
        last_name="Learner",
        role=UserRole.STUDENT,
    )
    student.set_password("student123")
    session.add(student)
    session.commit()
    return student


def test_list_teachers_returns_profiles(client, db_session):
    _, profile = create_teacher(db_session)

    response = client.get("/api/teachers")
    assert response.status_code == HTTPStatus.OK
    data = response.get_json()
    assert len(data["teachers"]) == 1
    assert data["teachers"][0]["id"] == profile.id


def test_student_can_submit_review(client, db_session):
    student = create_student(db_session)
    _, profile = create_teacher(db_session, email="teach2@example.com")

    login_res = client.post(
        "/auth/login",
        json={"email": student.email, "password": "student123"},
    )
    assert login_res.status_code == HTTPStatus.OK

    review_payload = {"rating": 5, "comment": "Fantastic teacher!"}
    response = client.post(
        f"/api/teachers/{profile.id}/reviews", json=review_payload
    )
    assert response.status_code == HTTPStatus.CREATED
    data = response.get_json()
    assert data["review"]["rating"] == 5
    assert "Fantastic" in data["review"]["comment"]


def test_inquiry_requires_authentication(client, db_session):
    _, profile = create_teacher(db_session, email="teach3@example.com")

    response = client.post(
        f"/api/teachers/{profile.id}/inquiries",
        json={"message": "Are you available evenings?"},
    )
    assert response.status_code == HTTPStatus.UNAUTHORIZED

    student = create_student(db_session, email="inquirer@example.com")
    login_res = client.post(
        "/auth/login",
        json={"email": student.email, "password": "student123"},
    )
    assert login_res.status_code == HTTPStatus.OK

    ok_response = client.post(
        f"/api/teachers/{profile.id}/inquiries",
        json={"message": "Are you available evenings?"},
    )
    assert ok_response.status_code == HTTPStatus.CREATED
    assert db_session.query(Inquiry).count() == 1


def test_scholarship_filtering(client):
    response = client.get("/api/scholarships?subject=stem")
    assert response.status_code == HTTPStatus.OK
    scholarships = response.get_json()["scholarships"]
    assert scholarships
    for scholarship in scholarships:
        subject = scholarship.get("eligibility", {}).get("subject", "").lower()
        assert subject in {"stem", "any"}

