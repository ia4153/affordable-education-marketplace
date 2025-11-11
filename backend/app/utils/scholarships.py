from __future__ import annotations

from decimal import Decimal
from typing import Any

SCHOLARSHIP_DATA: list[dict[str, Any]] = [
    {
        "name": "Future Teachers Grant",
        "description": "Support for aspiring teachers enrolled in certification programs.",
        "eligibility": {"level": "undergraduate", "subject": "education"},
        "amount": Decimal("1500.00"),
        "applicationUrl": "https://example.org/future-teachers",
    },
    {
        "name": "STEM Excellence Scholarship",
        "description": "Awarded to students pursuing science and engineering courses.",
        "eligibility": {"level": "undergraduate", "subject": "stem"},
        "amount": Decimal("2500.00"),
        "applicationUrl": "https://example.org/stem-excellence",
    },
    {
        "name": "Community Educator Fellowship",
        "description": "Supports community-based coaching center initiatives.",
        "eligibility": {"level": "professional", "subject": "education"},
        "amount": Decimal("2000.00"),
        "applicationUrl": "https://example.org/community-educator",
    },
    {
        "name": "Women in Tech Scholarship",
        "description": "Encourages women pursuing technology bootcamps or courses.",
        "eligibility": {"level": "bootcamp", "subject": "technology"},
        "amount": Decimal("3000.00"),
        "applicationUrl": "https://example.org/women-in-tech",
    },
    {
        "name": "Need-Based Learning Aid",
        "description": "Financial aid for learners with demonstrated financial need.",
        "eligibility": {"level": "any", "subject": "any"},
        "amount": Decimal("1000.00"),
        "applicationUrl": "https://example.org/learning-aid",
    },
]


def suggest_scholarships(
    level: str | None = None,
    subject: str | None = None,
    max_amount: Decimal | None = None,
) -> list[dict[str, Any]]:
    level_filter = (level or "").strip().lower()
    subject_filter = (subject or "").strip().lower()

    suggestions: list[dict[str, Any]] = []

    for scholarship in SCHOLARSHIP_DATA:
        eligibility = scholarship.get("eligibility", {})
        level_match = eligibility.get("level", "any")
        subject_match = eligibility.get("subject", "any")

        if level_filter and level_match not in {"any", level_filter}:
            continue
        if subject_filter and subject_match not in {"any", subject_filter}:
            continue

        amount = scholarship.get("amount")
        if max_amount is not None and amount is not None and amount > max_amount:
            continue

        suggestions.append(
            {
                "name": scholarship["name"],
                "description": scholarship["description"],
                "eligibility": scholarship.get("eligibility"),
                "amount": float(amount) if amount is not None else None,
                "applicationUrl": scholarship["applicationUrl"],
            }
        )

    return suggestions



