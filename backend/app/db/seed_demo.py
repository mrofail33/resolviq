"""Seed a local database with three demo cases built from the sample documents.

Each case is created empty and its sample document is run through
``ingest_document``, the same function the upload endpoint uses. The summaries,
amounts, dates and drafts on the dashboard are therefore real extractor output
(the rule-based mock unless AI_PROVIDER says otherwise), not hand-written data.

Seeding is skipped when the database already has any case.
"""

from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.cases import ingest_document
from app.models.case import Case, CaseCategory, CaseStatus, Deadline, User

DEMO_FILES = Path(__file__).resolve().parents[2] / "demo_files"
DEMO_EMAIL = "demo@resolviq.local"


@dataclass(frozen=True)
class DemoCase:
    title: str
    category: CaseCategory
    filename: str
    content_type: str
    status: CaseStatus
    deadline_label: str
    deadline_in_days: int


DEMO_CASES = [
    DemoCase(
        "BrightMart refund refused",
        CaseCategory.refund,
        "refund_dispute.txt",
        "text/plain",
        CaseStatus.waiting_on_company,
        "Follow up if BrightMart has not replied",
        10,
    ),
    DemoCase(
        "Northstar laptop hinge warranty denied",
        CaseCategory.warranty,
        "warranty_denial.txt",
        "text/plain",
        CaseStatus.follow_up_needed,
        "Send warranty appeal citing SB-114",
        3,
    ),
    DemoCase(
        "SkyLark Air cancelled flight refund",
        CaseCategory.travel,
        "flight_cancellation.pdf",
        "application/pdf",
        CaseStatus.draft,
        "File a DOT complaint if no cash refund",
        21,
    ),
]


def seed_demo(db: Session, today: date | None = None) -> int:
    """Create the demo cases and return how many were created (0 if skipped)."""
    if db.scalar(select(Case.id).limit(1)) is not None:
        return 0
    today = today or date.today()

    user = db.scalar(select(User).where(User.email == DEMO_EMAIL))
    if user is None:
        user = User(email=DEMO_EMAIL, full_name="Demo User")
        db.add(user)
        db.flush()

    for demo in DEMO_CASES:
        case = Case(user_id=user.id, title=demo.title, category=demo.category, status=demo.status)
        db.add(case)
        db.flush()
        content = (DEMO_FILES / demo.filename).read_bytes()
        ingest_document(db, case, demo.filename, demo.content_type, content)
        db.add(
            Deadline(
                case_id=case.id,
                label=demo.deadline_label,
                due_date=today + timedelta(days=demo.deadline_in_days),
            )
        )
    db.commit()
    return len(DEMO_CASES)


if __name__ == "__main__":
    from app.db.session import Base, SessionLocal, engine

    Base.metadata.create_all(bind=engine)
    with SessionLocal() as session:
        created = seed_demo(session)
    print(f"Seeded {created} demo cases." if created else "Database already has cases; nothing seeded.")
