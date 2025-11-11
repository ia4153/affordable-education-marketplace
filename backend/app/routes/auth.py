from __future__ import annotations

from decimal import Decimal
from http import HTTPStatus

from flask import Blueprint, jsonify, request
from flask_login import current_user, login_required, login_user, logout_user

from ..extensions import db, login_manager
from ..models import TeacherProfile, User, UserRole

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


@login_manager.user_loader
def load_user(user_id: str) -> User | None:
    if user_id and user_id.isdigit():
        return db.session.get(User, int(user_id))
    return None


def _serialize_user(user: User) -> dict[str, object]:
    payload: dict[str, object] = {
        "id": user.id,
        "email": user.email,
        "role": user.role.value,
        "firstName": user.first_name,
        "lastName": user.last_name,
        "phoneNumber": user.phone_number,
    }

    if user.teacher_profile:
        profile = user.teacher_profile
        payload["teacherProfile"] = {
            "id": profile.id,
            "subjects": profile.subjects,
            "hourlyRate": float(profile.hourly_rate) if profile.hourly_rate else None,
            "availableOnline": profile.available_online,
            "experienceYears": profile.experience_years,
            "qualification": profile.qualification,
        }

    return payload


@auth_bp.route("/signup", methods=["POST"])
def signup():
    data = request.get_json(silent=True) or {}
    required_fields = {"email", "password", "firstName", "lastName", "role"}
    missing = required_fields - data.keys()
    if missing:
        return (
            jsonify({"error": f"Missing fields: {', '.join(sorted(missing))}"}),
            HTTPStatus.BAD_REQUEST,
        )

    email = data["email"].strip().lower()
    role_raw = data["role"].strip().lower()

    try:
        role = UserRole(role_raw)
    except ValueError:
        return (
            jsonify({"error": "Invalid role. Use 'student' or 'teacher'."}),
            HTTPStatus.BAD_REQUEST,
        )

    if User.query.filter_by(email=email).first():
        return jsonify({"error": "Email already registered."}), HTTPStatus.CONFLICT

    user = User(
        email=email,
        role=role,
        first_name=data["firstName"].strip(),
        last_name=data["lastName"].strip(),
        phone_number=data.get("phoneNumber"),
    )
    user.set_password(data["password"])

    if role is UserRole.TEACHER:
        teacher_profile = TeacherProfile(
            biography=data.get("biography"),
            experience_years=data.get("experienceYears") or 0,
            subjects=data.get("subjects"),
            hourly_rate=_parse_decimal(data.get("hourlyRate")),
            available_online=data.get("availableOnline", True),
            qualification=data.get("qualification"),
        )
        user.teacher_profile = teacher_profile

    db.session.add(user)
    db.session.commit()

    login_user(user)

    return jsonify({"user": _serialize_user(user)}), HTTPStatus.CREATED


@auth_bp.route("/login", methods=["POST"])
def login():
    if current_user.is_authenticated:
        return jsonify({"user": _serialize_user(current_user)})

    data = request.get_json(silent=True) or {}
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not email or not password:
        return (
            jsonify({"error": "Email and password are required."}),
            HTTPStatus.BAD_REQUEST,
        )

    user = User.query.filter_by(email=email).first()
    if not user or not user.check_password(password):
        return (
            jsonify({"error": "Invalid email or password."}),
            HTTPStatus.UNAUTHORIZED,
        )

    login_user(user)
    return jsonify({"user": _serialize_user(user)}), HTTPStatus.OK


@auth_bp.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    return jsonify({"success": True}), HTTPStatus.OK


@auth_bp.route("/me", methods=["GET"])
@login_required
def me():
    return jsonify({"user": _serialize_user(current_user)}), HTTPStatus.OK


def _parse_decimal(value) -> Decimal | None:
    if value is None or value == "":
        return None
    try:
        return Decimal(str(value))
    except (ValueError, TypeError):
        return None

