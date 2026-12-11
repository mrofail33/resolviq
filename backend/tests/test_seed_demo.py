from datetime import date
from decimal import Decimal

from app.db.init_db import init_db
from app.db.seed_demo import DEMO_CASES, DEMO_FILES, seed_demo
from app.db.session import SessionLocal

TODAY = date(2026, 12, 1)


def _seed():
    with SessionLocal() as db:
        return seed_demo(db, today=TODAY)


def test_every_demo_file_exists():
    for demo in DEMO_CASES:
        assert (DEMO_FILES / demo.filename).is_file(), demo.filename


def test_seed_runs_each_sample_through_the_extractor(client):
    assert _seed() == 3
    cases = {case["title"]: case for case in client.get("/cases").json()}
    assert len(cases) == 3

    refund = cases["BrightMart refund refused"]
    assert refund["company"] == "BrightMart"
    assert Decimal(refund["disputed_amount"]) == Decimal("300")
    assert refund["status"] == "waiting_on_company"

    warranty = cases["Northstar laptop hinge warranty denied"]
    assert warranty["company"] == "Northstar Laptops"
    assert Decimal(warranty["disputed_amount"]) == Decimal("1249.99")
    assert [d["date"] for d in warranty["important_dates"]] == ["2026-03-14", "2026-09-02"]
    assert warranty["status"] == "follow_up_needed"

    travel = cases["SkyLark Air cancelled flight refund"]
    assert travel["company"] == "SkyLark Air"
    assert Decimal(travel["disputed_amount"]) == Decimal("412.60")
    assert "Itinerary" in travel["evidence"]
    assert travel["status"] == "draft"

    for case in cases.values():
        assert case["analysis_provider"] == "mock"
        assert case["fallback_reason"] is None
        assert case["generated_draft"].startswith("Subject:")
        assert len(case["deadlines"]) == 1


def test_seed_deadlines_are_relative_to_today(client):
    _seed()
    due = sorted(c["deadlines"][0]["due_date"] for c in client.get("/cases").json())
    assert due == ["2026-12-04", "2026-12-11", "2026-12-22"]


def test_seed_skips_a_database_that_already_has_cases(client):
    client.post("/cases", json={"title": "Existing case", "category": "refund"})
    assert _seed() == 0
    assert len(client.get("/cases").json()) == 1


def test_init_db_seeds_once(client):
    assert init_db() == 3
    assert init_db() == 0
    assert len(client.get("/cases").json()) == 3


def test_empty_upload_rejected(client):
    case_id = client.post("/cases", json={"title": "Empty upload", "category": "refund"}).json()["id"]
    response = client.post(
        f"/cases/{case_id}/documents", files={"file": ("empty.txt", b"", "text/plain")}
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "Uploaded document is empty"


def test_mock_summary_ends_with_a_single_period(client):
    _seed()
    for case in client.get("/cases").json():
        assert case["summary"].endswith(".") and not case["summary"].endswith(".."), case["summary"]
