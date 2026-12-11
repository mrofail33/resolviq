# Resolviq

[![CI](https://github.com/mrofail33/resolviq/actions/workflows/ci.yml/badge.svg)](https://github.com/mrofail33/resolviq/actions/workflows/ci.yml)

## What it is

Resolviq helps someone put together a consumer dispute: a refused refund, a denied warranty claim, or a cancelled trip the provider won't pay back. You open a case and upload a receipt, denial email or booking as a text file or PDF. The app pulls out the company, the amount in dispute and the dates, lists the evidence it found and anything missing, and writes a first draft of the complaint letter. You can then edit the draft, set the case status and track deadlines.

It is a React and TypeScript front end on a FastAPI back end, with SQLAlchemy over PostgreSQL. By default, extraction uses a rule-based mock, so it runs without an API key. A live-model path is optional (see Limitations).

## Screenshot

![Case dashboard with the seeded demo cases](docs/screenshots/resolviq-dashboard.png)

The three cases in this screenshot come from the seeded demo below. Their company, amount, dates, evidence and draft are what the mock extractor produced from the sample documents. None of it is typed in by hand.

## Run it

You need Python 3.11–3.13, Node.js 20+ and Docker (for Postgres).

```bash
docker compose up -d
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
# Copy .env.example to .env; AI_PROVIDER=mock needs no API key.
python -m app.db.init_db
uvicorn app.main:app --reload
```

In a second terminal:

```bash
cd frontend
npm ci
npm run dev
```

Open http://localhost:5173. The API docs are at http://localhost:8000/docs.

### Seeded demo

On an empty database, `python -m app.db.init_db` creates the tables and seeds three cases, one per category. Each case is created empty, and then its sample document goes through `ingest_document`, the same function the upload endpoint calls. When the database already has cases, the seed does nothing.

| Case | Sample input | Extracted |
|---|---|---|
| BrightMart refund refused | [`refund_dispute.txt`](backend/demo_files/refund_dispute.txt) | BrightMart, $300.00, 2026-07-02 and 2026-07-16 |
| Northstar laptop hinge warranty denied | [`warranty_denial.txt`](backend/demo_files/warranty_denial.txt) | Northstar Laptops, $1,249.99, 2026-03-14 and 2026-09-02 |
| SkyLark Air cancelled flight refund | [`flight_cancellation.pdf`](backend/demo_files/flight_cancellation.pdf) | SkyLark Air, $412.60, 2026-10-03 and 2026-10-04; flags a missing receipt |

The PDF exercises the PDF text path. [`scripts/make_sample_pdf.py`](backend/scripts/make_sample_pdf.py) regenerates it. You can also upload any of these files to a new case through the UI.

`python -m app.db.init_db` is safe to run on an existing database. It only creates missing tables, such as `analysis_runs`, and leaves existing cases alone. Older cases that have no recorded run show unknown provenance until they are analyzed again.

## Test it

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

The backend has 25 tests. They cover:

- **Case workflow:** create, upload, status and deadlines.
- **Rejected input:** invalid categories, empty uploads and schema validation failures.
- **Extraction:** currency formats and impossible calendar dates.
- **Provenance:** which provider produced each analysis, and why it fell back.
- **Seeded demo:** what is extracted from each sample, deadlines relative to the seed date, and that a second seed run does nothing.

GitHub Actions runs the backend tests and the frontend production build on every push.

The extraction benchmark generates 45 synthetic documents from three templates and scores 135 exact-match checks for company, amount and date. Per-field results are saved in `backend/evaluation/results/`. It measures the **rule-based mock**, not an LLM. Category comes from the user, and the templated reasons aren't scored as extracted facts. Older results used a different scoring scheme, so don't compare them directly. See [evaluation methodology](docs/evaluation-dataset.md) and the [currency parsing regression](docs/currency-parsing-case-study.md).

## Limitations

- **Prototype only.** This is not legal advice. Every extracted field is something to check, not a verified fact.
- **The default extractor is rules.** It finds the first dollar amount, the first matching company pattern and up to three ISO dates. Documents that state these in other forms will be read wrongly.
- **The live-model path is untested.** The tests never call the optional live model. If the live call fails or no key is set, the response says the output came from the mock and gives a non-sensitive reason.
- **Validation is structural.** Schema validation checks shape, not whether the facts are right. Drafts are templated in both modes.
- **No real multi-user security.** The optional `DEMO_API_KEY` is a single shared key, not per-user authorization. Every case is visible to anyone who can call the API.
- **Uploads are unchecked.** There is no file size limit, and the only type check is the `.pdf` extension.
- **No proven deployment.** Deployment files are included ([deployment notes](docs/deployment-proof.md), [security boundaries](docs/security-notes.md)), but they don't prove a live deployment exists.

## Next

- **Login and per-user case ownership.** Include a test that one user can't read another user's case.
- **Upload limits.** Cap file size and check content type on upload.
- **Live-model evaluation.** Run the 45-document benchmark against the live-model path, so the mock and the model can be compared on the same checks.
- **Better dates.** Extract dates written as "July 2, 2026", and label each one (purchase, denial, deadline) instead of "Mentioned date".

## License

[MIT](LICENSE)
