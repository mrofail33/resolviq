# Structured Extraction Evaluation

The default extraction client is a deterministic, rule-based mock. An optional live-model integration exists, but no live-model accuracy is established by these results.

## Current benchmark

Run `python scripts/benchmark_extraction.py` from `backend/`.
The benchmark generates 45 synthetic documents from three templates (15 per category) and checks company, amount, and date against known answers: 135 exact-match field checks.

The corrected local run passed 135/135 checks, with 45/45 schema-valid outputs. Per-field accuracy is recorded separately in `backend/evaluation/results/resolviq_extraction_summary.json`. Those results apply only to the generated templates. They do not establish performance on varied real documents, PDFs, or live LLM responses.

Category is selected by the user. Reason text is templated from that category, so neither is counted as extracted information. The earlier 83.3% aggregate used 180 checks including templated reasons and contained a case-sensitive company-matching defect; it is superseded and not directly comparable.

## Provenance

Structured output carries application-controlled `analysis_provider` and `fallback_reason` fields. The API persists them in `analysis_runs`, returns the latest run on case reads, and the dashboard labels demo output. Provider exceptions record only their type, not potentially sensitive exception messages. Tests exercise both success and failure with substitutes; they make no live API calls.

## Additional regression coverage

Tests cover grouped currency amounts, malformed currency, zero amounts, invalid calendar dates, capitalized company labels, model metadata overrides, missing configuration, and persisted provenance. See [currency parsing case study](currency-parsing-case-study.md).

## Remaining limitations

The benchmark uses three repeated templates. Broader evaluation needs independently authored documents, ambiguous/missing fields, multiple currencies, and separate live-provider results. Schema validity does not mean the extracted facts are correct.
