# Resolviq

[![CI](https://github.com/mrofail33/resolviq/actions/workflows/ci.yml/badge.svg)](https://github.com/mrofail33/resolviq/actions/workflows/ci.yml)

A React and FastAPI application for organizing refund, warranty, and travel disputes. Users upload PDF/text evidence, review structured case details, edit a claim draft, and track status and deadlines.

![Case dashboard](docs/screenshots/resolviq-dashboard.png)

## Implementation

- React/TypeScript dashboard and FastAPI REST API.
- SQLAlchemy models backed by PostgreSQL; SQLite is used by automated tests.
- PDF/text ingestion and Pydantic validation of structured case analysis.
- Rule-based mock extraction by default; optional live-model integration.
- Extraction source and fallback reason are stored per analysis and returned on case reload. The interface labels demo output.
- Tests for case workflows, invalid categories, validation failures, currency formats, invalid calendar dates, and fallback provenance.
- GitHub Actions runs backend tests and the frontend production build.

## Run locally

Use Python 3.11-3.13 and Node.js 20+.

```bash
docker compose up -d
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
# Copy .env.example to .env; AI_PROVIDER=mock runs without an API key.
python -m app.db.init_db
uvicorn app.main:app --reload
```

In another terminal:

```bash
cd frontend
npm ci
npm run dev
```

Open http://localhost:5173; API documentation is at http://localhost:8000/docs.
Upload `backend/demo_files/refund_dispute.txt` to try a case.

## Verification

```bash
cd backend
python -m pytest tests -q
python scripts/benchmark_extraction.py
```

```bash
cd frontend
npm ci
npm run build
```

Run `python -m app.db.init_db` when upgrading an existing local database to create the new `analysis_runs` table. No existing case columns are changed. Older cases without a recorded run have unknown provenance until analyzed again.

## Evaluation boundaries

The extraction benchmark generates 45 synthetic documents from three templates and scores 135 exact-match checks for company, amount, and date. Per-field results and provider metadata are saved in `backend/evaluation/results/`. This evaluates the **rule-based mock**, not an LLM. Category is supplied by the user, and templated reasons are not scored as extracted facts. Historical results used a different scoring scheme and must not be compared directly.

See [evaluation methodology](docs/evaluation-dataset.md) and [currency parsing regression](docs/currency-parsing-case-study.md).

## Limitations

This is a prototype. The optional live-model path has not been validated by the local mock tests. If live extraction fails or its key is absent, the response explicitly identifies mock output and a non-sensitive failure category. Draft text is templated in both modes. Schema validation checks structure, not factual accuracy. The demo API-key boundary is not multi-user authorization. Deployment files and verification workflows are included; their presence alone does not prove a live deployment.

See [deployment instructions](docs/deployment-proof.md) and [security boundaries](docs/security-notes.md).
