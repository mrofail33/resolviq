from app.db.seed_demo import seed_demo
from app.db.session import Base, SessionLocal, engine


def init_db() -> int:
    """Create any missing tables, then seed the demo cases into an empty database."""
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        return seed_demo(db)


if __name__ == "__main__":
    created = init_db()
    print(f"Tables ready. Seeded {created} demo cases." if created else "Tables ready. Existing cases kept.")
