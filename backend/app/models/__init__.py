from __future__ import annotations

import enum
from datetime import datetime
from typing import Optional

from flask_login import UserMixin
from sqlalchemy import func
from werkzeug.security import check_password_hash, generate_password_hash

from ..extensions import db


class TimestampMixin:
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )


class UserRole(enum.Enum):
    STUDENT = "student"
    TEACHER = "teacher"


class User(UserMixin, TimestampMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.Enum(UserRole), default=UserRole.STUDENT, nullable=False)
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    phone_number = db.Column(db.String(30))

    teacher_profile = db.relationship(
        "TeacherProfile",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
    )
    reviews = db.relationship(
        "Review", back_populates="student", cascade="all, delete-orphan"
    )
    inquiries = db.relationship(
        "Inquiry", back_populates="student", cascade="all, delete-orphan"
    )

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    def __repr__(self) -> str:
        return f"<User {self.email} ({self.role.value})>"


class Location(TimestampMixin, db.Model):
    __tablename__ = "locations"

    id = db.Column(db.Integer, primary_key=True)
    address_line = db.Column(db.String(255))
    city = db.Column(db.String(120), nullable=False)
    state = db.Column(db.String(120))
    postal_code = db.Column(db.String(20))
    latitude = db.Column(db.Numeric(10, 6))
    longitude = db.Column(db.Numeric(10, 6))

    teachers = db.relationship(
        "TeacherProfile", back_populates="location", cascade="all, delete"
    )

    def __repr__(self) -> str:
        return f"<Location {self.city}, {self.state}>"


class TeacherProfile(TimestampMixin, db.Model):
    __tablename__ = "teacher_profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    location_id = db.Column(db.Integer, db.ForeignKey("locations.id"))
    biography = db.Column(db.Text)
    experience_years = db.Column(db.Integer, default=0)
    subjects = db.Column(db.String(255))
    hourly_rate = db.Column(db.Numeric(10, 2))
    available_online = db.Column(db.Boolean, default=True, nullable=False)
    qualification = db.Column(db.String(255))

    user = db.relationship("User", back_populates="teacher_profile")
    location = db.relationship("Location", back_populates="teachers")
    courses = db.relationship(
        "Course", back_populates="teacher", cascade="all, delete-orphan"
    )
    reviews = db.relationship(
        "Review", back_populates="teacher", cascade="all, delete-orphan"
    )
    inquiries = db.relationship(
        "Inquiry", back_populates="teacher", cascade="all, delete-orphan"
    )

    @property
    def average_rating(self) -> Optional[float]:
        if not self.reviews:
            return None
        return db.session.query(func.avg(Review.rating)).filter_by(
            teacher_id=self.id
        ).scalar()

    def __repr__(self) -> str:
        return f"<TeacherProfile user_id={self.user_id}>"


class Course(TimestampMixin, db.Model):
    __tablename__ = "courses"

    id = db.Column(db.Integer, primary_key=True)
    teacher_id = db.Column(
        db.Integer, db.ForeignKey("teacher_profiles.id"), nullable=False
    )
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text)
    fee = db.Column(db.Numeric(10, 2), nullable=False)
    mode = db.Column(db.String(50), default="offline")
    duration_weeks = db.Column(db.Integer)
    category = db.Column(db.String(100))

    teacher = db.relationship("TeacherProfile", back_populates="courses")
    reviews = db.relationship(
        "Review", back_populates="course", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Course {self.title} by {self.teacher_id}>"


class Review(TimestampMixin, db.Model):
    __tablename__ = "reviews"

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    teacher_id = db.Column(
        db.Integer, db.ForeignKey("teacher_profiles.id"), nullable=False
    )
    course_id = db.Column(db.Integer, db.ForeignKey("courses.id"))
    rating = db.Column(db.Integer, nullable=False)
    comment = db.Column(db.Text)

    student = db.relationship("User", back_populates="reviews")
    teacher = db.relationship("TeacherProfile", back_populates="reviews")
    course = db.relationship("Course", back_populates="reviews")

    def __repr__(self) -> str:
        return f"<Review {self.rating} for teacher {self.teacher_id}>"


class Scholarship(TimestampMixin, db.Model):
    __tablename__ = "scholarships"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text)
    eligibility_criteria = db.Column(db.Text)
    amount = db.Column(db.Numeric(10, 2))
    application_url = db.Column(db.String(255))
    category = db.Column(db.String(100))
    level = db.Column(db.String(100))
    subject_focus = db.Column(db.String(100))

    def __repr__(self) -> str:
        return f"<Scholarship {self.name}>"


class InquiryStatus(enum.Enum):
    NEW = "new"
    IN_PROGRESS = "in_progress"
    CLOSED = "closed"


class Inquiry(TimestampMixin, db.Model):
    __tablename__ = "inquiries"

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    teacher_id = db.Column(
        db.Integer, db.ForeignKey("teacher_profiles.id"), nullable=False
    )
    message = db.Column(db.Text, nullable=False)
    status = db.Column(db.Enum(InquiryStatus), default=InquiryStatus.NEW, nullable=False)
    notes = db.Column(db.Text)

    student = db.relationship("User", back_populates="inquiries")
    teacher = db.relationship("TeacherProfile", back_populates="inquiries")

    def __repr__(self) -> str:
        return f"<Inquiry {self.id} status={self.status.value}>"


__all__ = [
    "User",
    "TeacherProfile",
    "Course",
    "Review",
    "Scholarship",
    "Inquiry",
    "Location",
    "UserRole",
    "InquiryStatus",
]

