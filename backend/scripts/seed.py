import os
from decimal import Decimal

from app import create_app
from app.extensions import db
from app.models import Course, Location, TeacherProfile, User, UserRole


def main():
    os.environ.setdefault("FLASK_ENV", "development")
    os.environ.setdefault("DATABASE_URL", "sqlite:///affordable_education.db")
    app = create_app()

    with app.app_context():
        # Ensure tables exist (in case migrations weren't run)
        db.create_all()

        if User.query.filter_by(email="alice.tutor@example.com").first():
            print("Sample data already present. Skipping.")
            return

        # Locations
        loc1 = Location(
            address_line="123 Main St",
            city="Chicago",
            state="IL",
            postal_code="60601",
            latitude=41.8832,
            longitude=-87.6324,
        )
        loc2 = Location(
            address_line="500 Market St",
            city="San Francisco",
            state="CA",
            postal_code="94105",
            latitude=37.7890,
            longitude=-122.4010,
        )
        loc3 = Location(
            address_line="1 Oxford St",
            city="Boston",
            state="MA",
            postal_code="02138",
            latitude=42.3751,
            longitude=-71.1056,
        )
        db.session.add_all([loc1, loc2, loc3])
        db.session.flush()

        # Teachers
        alice = User(
            email="alice.tutor@example.com",
            first_name="Alice",
            last_name="Nguyen",
            role=UserRole.TEACHER,
        )
        alice.set_password("password123")
        alice_profile = TeacherProfile(
            biography="STEM educator with 8 years of experience. Focused on practical problem solving.",
            experience_years=8,
            subjects="Math, Physics, Chemistry",
            hourly_rate=Decimal("30.00"),
            available_online=True,
            qualification="MSc Physics",
            location=loc1,
        )
        alice.teacher_profile = alice_profile

        ben = User(
            email="ben.coach@example.com",
            first_name="Ben",
            last_name="Carter",
            role=UserRole.TEACHER,
        )
        ben.set_password("password123")
        ben_profile = TeacherProfile(
            biography="Test-prep specialist for SAT/ACT with personalized strategies.",
            experience_years=6,
            subjects="English, Math, Test Prep",
            hourly_rate=Decimal("25.00"),
            available_online=True,
            qualification="B.Ed",
            location=loc2,
        )
        ben.teacher_profile = ben_profile

        clara = User(
            email="clara.instructor@example.com",
            first_name="Clara",
            last_name="Singh",
            role=UserRole.TEACHER,
        )
        clara.set_password("password123")
        clara_profile = TeacherProfile(
            biography="Computer science tutor specializing in Python and data structures.",
            experience_years=5,
            subjects="Computer Science, Python, Data Structures",
            hourly_rate=Decimal("35.00"),
            available_online=False,
            qualification="MEng CS",
            location=loc3,
        )
        clara.teacher_profile = clara_profile

        db.session.add_all([alice, ben, clara])
        db.session.flush()

        # Courses
        courses = [
            Course(
                teacher=alice_profile,
                title="Algebra Foundations",
                description="Master linear equations, inequalities, and functions.",
                fee=Decimal("199.00"),
                mode="online",
                duration_weeks=6,
                category="Math",
            ),
            Course(
                teacher=alice_profile,
                title="High School Physics",
                description="Conceptual mechanics and electricity with practice problems.",
                fee=Decimal("249.00"),
                mode="offline",
                duration_weeks=8,
                category="Physics",
            ),
            Course(
                teacher=ben_profile,
                title="SAT Math Intensive",
                description="Targeted SAT math prep with drills and mock tests.",
                fee=Decimal("299.00"),
                mode="online",
                duration_weeks=4,
                category="Test Prep",
            ),
            Course(
                teacher=clara_profile,
                title="Python for Beginners",
                description="Hands-on Python course for absolute beginners.",
                fee=Decimal("199.00"),
                mode="offline",
                duration_weeks=6,
                category="Programming",
            ),
        ]
        db.session.add_all(courses)
        db.session.commit()

        print("Seed data inserted successfully.")


if __name__ == "__main__":
    main()



