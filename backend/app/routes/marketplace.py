from __future__ import annotations

from decimal import Decimal
from http import HTTPStatus
from typing import Any, Iterable

from flask import Blueprint, jsonify, request
from flask_login import current_user, login_required
from geopy.distance import geodesic
from sqlalchemy import func
from sqlalchemy.orm import joinedload

from ..extensions import db
from ..models import (
    Course,
    Inquiry,
    InquiryStatus,
    Location,
    Review,
    TeacherProfile,
    UserRole,
)
from ..utils import suggest_scholarships

market_bp = Blueprint("market", __name__, url_prefix="/api")


@market_bp.route("/teachers", methods=["GET"])
def list_teachers():
    subject = request.args.get("subject")
    city = request.args.get("city")
    available_online = request.args.get("availableOnline")
    min_fee = _parse_decimal(request.args.get("minFee"))
    max_fee = _parse_decimal(request.args.get("maxFee"))
    min_rating = request.args.get("minRating", type=float)
    sort_by = request.args.get("sort", default="rating")

    user_lat = request.args.get("lat", type=float)
    user_lng = request.args.get("lng", type=float)
    max_distance = request.args.get("radiusKm", type=float)

    query = (
        TeacherProfile.query.options(joinedload(TeacherProfile.location))
        .options(joinedload(TeacherProfile.user))
        .options(joinedload(TeacherProfile.courses))
    )

    if subject:
        like_pattern = f"%{subject.strip().lower()}%"
        query = query.filter(
            func.lower(func.coalesce(TeacherProfile.subjects, "")).like(like_pattern)
        )

    if city:
        query = query.join(Location).filter(func.lower(Location.city) == city.lower())

    if available_online is not None:
        query = query.filter(
            TeacherProfile.available_online == (available_online.lower() == "true")
        )

    if min_fee is not None:
        query = query.filter(TeacherProfile.hourly_rate >= min_fee)
    if max_fee is not None:
        query = query.filter(TeacherProfile.hourly_rate <= max_fee)

    teachers = query.all()

    results: list[dict[str, Any]] = []

    for teacher in teachers:
        serialized = _serialize_teacher_profile(teacher)

        if min_rating is not None:
            rating = serialized.get("averageRating")
            if rating is None or rating < min_rating:
                continue

        if user_lat is not None and user_lng is not None:
            distance_km = _calculate_distance_km(
                user_lat, user_lng, teacher.location
            )
            serialized["distanceKm"] = distance_km
            if max_distance is not None and (
                distance_km is None or distance_km > max_distance
            ):
                continue

        results.append(serialized)

    results = _sort_teachers(results, sort_by)

    return jsonify({"teachers": results}), HTTPStatus.OK


@market_bp.route("/teachers/<int:teacher_id>", methods=["GET"])
def teacher_detail(teacher_id: int):
    teacher = (
        TeacherProfile.query.options(joinedload(TeacherProfile.location))
        .options(joinedload(TeacherProfile.courses))
        .options(joinedload(TeacherProfile.reviews).joinedload(Review.student))
        .filter_by(id=teacher_id)
        .first()
    )
    if not teacher:
        return jsonify({"error": "Teacher not found"}), HTTPStatus.NOT_FOUND

    data = _serialize_teacher_profile(teacher, include_relations=True)
    return jsonify({"teacher": data}), HTTPStatus.OK


@market_bp.route("/courses", methods=["GET"])
def list_courses():
    subject = request.args.get("subject")
    mode = request.args.get("mode")
    max_fee = _parse_decimal(request.args.get("maxFee"))

    query = Course.query.options(joinedload(Course.teacher).joinedload(TeacherProfile.user))

    if subject:
        query = query.filter(func.lower(Course.title).contains(subject.lower()))
    if mode:
        query = query.filter(func.lower(Course.mode) == mode.lower())
    if max_fee is not None:
        query = query.filter(Course.fee <= max_fee)

    courses = [_serialize_course(course) for course in query.all()]
    return jsonify({"courses": courses}), HTTPStatus.OK


@market_bp.route("/teachers/<int:teacher_id>/reviews", methods=["GET"])
def list_reviews(teacher_id: int):
    reviews = (
        Review.query.options(joinedload(Review.student))
        .filter_by(teacher_id=teacher_id)
        .order_by(Review.created_at.desc())
        .all()
    )
    serialized = [_serialize_review(review) for review in reviews]
    return jsonify({"reviews": serialized}), HTTPStatus.OK


@market_bp.route("/teachers/<int:teacher_id>/reviews", methods=["POST"])
@login_required
def create_review(teacher_id: int):
    if current_user.role != UserRole.STUDENT:
        return jsonify({"error": "Only students can submit reviews."}), HTTPStatus.FORBIDDEN

    teacher = db.session.get(TeacherProfile, teacher_id)
    if not teacher:
        return jsonify({"error": "Teacher not found."}), HTTPStatus.NOT_FOUND

    payload = request.get_json(silent=True) or {}
    rating = payload.get("rating")
    comment = payload.get("comment", "")
    course_id = payload.get("courseId")

    if rating is None:
        return jsonify({"error": "Rating is required."}), HTTPStatus.BAD_REQUEST

    try:
        rating_value = int(rating)
    except (TypeError, ValueError):
        return jsonify({"error": "Rating must be an integer 1-5."}), HTTPStatus.BAD_REQUEST

    if rating_value < 1 or rating_value > 5:
        return jsonify({"error": "Rating must be between 1 and 5."}), HTTPStatus.BAD_REQUEST

    review = Review(
        student_id=current_user.id,
        teacher_id=teacher_id,
        course_id=course_id,
        rating=rating_value,
        comment=comment,
    )

    db.session.add(review)
    db.session.commit()

    return jsonify({"review": _serialize_review(review)}), HTTPStatus.CREATED


@market_bp.route("/teachers/<int:teacher_id>/inquiries", methods=["POST"])
@login_required
def create_inquiry(teacher_id: int):
    if current_user.role != UserRole.STUDENT:
        return jsonify({"error": "Only students can submit inquiries."}), HTTPStatus.FORBIDDEN

    teacher = db.session.get(TeacherProfile, teacher_id)
    if not teacher:
        return jsonify({"error": "Teacher not found."}), HTTPStatus.NOT_FOUND

    payload = request.get_json(silent=True) or {}
    message = payload.get("message", "").strip()

    if not message:
        return jsonify({"error": "Message is required."}), HTTPStatus.BAD_REQUEST

    inquiry = Inquiry(
        student_id=current_user.id,
        teacher_id=teacher_id,
        message=message,
        status=InquiryStatus.NEW,
    )
    db.session.add(inquiry)
    db.session.commit()

    return jsonify({"inquiry": _serialize_inquiry(inquiry)}), HTTPStatus.CREATED


@market_bp.route("/scholarships", methods=["GET"])
def list_scholarships():
    level = request.args.get("level")
    subject = request.args.get("subject")
    max_amount = _parse_decimal(request.args.get("maxAmount"))

    scholarships = suggest_scholarships(level, subject, max_amount)
    return jsonify({"scholarships": scholarships}), HTTPStatus.OK


def _serialize_teacher_profile(
    teacher: TeacherProfile, *, include_relations: bool = False
) -> dict[str, Any]:
    data: dict[str, Any] = {
        "id": teacher.id,
        "userId": teacher.user_id,
        "biography": teacher.biography,
        "subjects": teacher.subjects,
        "hourlyRate": float(teacher.hourly_rate) if teacher.hourly_rate else None,
        "availableOnline": teacher.available_online,
        "experienceYears": teacher.experience_years,
        "qualification": teacher.qualification,
        "averageRating": _safe_float(teacher.average_rating),
        "location": _serialize_location(teacher.location)
        if teacher.location
        else None,
        "teacherName": f"{teacher.user.first_name} {teacher.user.last_name}",
    }

    if include_relations:
        data["courses"] = [_serialize_course(course) for course in teacher.courses]
        data["reviews"] = [_serialize_review(review) for review in teacher.reviews]

    return data


def _serialize_course(course: Course) -> dict[str, Any]:
    return {
        "id": course.id,
        "teacherId": course.teacher_id,
        "title": course.title,
        "description": course.description,
        "fee": float(course.fee) if course.fee else None,
        "mode": course.mode,
        "durationWeeks": course.duration_weeks,
        "category": course.category,
        "teacherName": f"{course.teacher.user.first_name} {course.teacher.user.last_name}",
    }


def _serialize_review(review: Review) -> dict[str, Any]:
    student_name = f"{review.student.first_name} {review.student.last_name}" if review.student else None
    return {
        "id": review.id,
        "rating": review.rating,
        "comment": review.comment,
        "studentName": student_name,
        "createdAt": review.created_at.isoformat() if review.created_at else None,
    }


def _serialize_inquiry(inquiry: Inquiry) -> dict[str, Any]:
    return {
        "id": inquiry.id,
        "teacherId": inquiry.teacher_id,
        "studentId": inquiry.student_id,
        "message": inquiry.message,
        "status": inquiry.status.value if inquiry.status else None,
        "createdAt": inquiry.created_at.isoformat() if inquiry.created_at else None,
    }


def _serialize_location(location: Location) -> dict[str, Any]:
    return {
        "id": location.id,
        "addressLine": location.address_line,
        "city": location.city,
        "state": location.state,
        "postalCode": location.postal_code,
        "latitude": float(location.latitude) if location.latitude else None,
        "longitude": float(location.longitude) if location.longitude else None,
    }


def _calculate_distance_km(
    user_lat: float, user_lng: float, location: Location | None
) -> float | None:
    if not location or not location.latitude or not location.longitude:
        return None
    try:
        distance = geodesic(
            (user_lat, user_lng),
            (float(location.latitude), float(location.longitude)),
        ).kilometers
    except ValueError:
        return None
    return round(distance, 2)


def _parse_decimal(value: str | None) -> Decimal | None:
    if value is None or value == "":
        return None
    try:
        return Decimal(str(value))
    except (ValueError, TypeError):
        return None


def _safe_float(value: float | Decimal | None) -> float | None:
    if value is None:
        return None
    return float(value)


def _sort_teachers(
    teachers: Iterable[dict[str, Any]], sort_by: str
) -> list[dict[str, Any]]:
    sort_key = sort_by.lower()
    if sort_key == "fee":
        return sorted(
            teachers,
            key=lambda teacher: (
                teacher.get("hourlyRate") or float("inf"),
                teacher.get("teacherName"),
            ),
        )
    if sort_key == "distance":
        return sorted(
            teachers,
            key=lambda teacher: (
                teacher.get("distanceKm") or float("inf"),
                teacher.get("teacherName"),
            ),
        )
    # default to rating
    return sorted(
        teachers,
        key=lambda teacher: (
            -(teacher.get("averageRating") or 0),
            teacher.get("teacherName"),
        ),
    )

