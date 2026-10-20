import json
from decimal import Decimal
from pathlib import Path

from app.models.case import CaseCategory
from app.services.ai import MockAIClient


def test_mock_ai_extracts_known_eval_fields():
    dataset = json.loads(Path("evaluation/case_extraction_eval.json").read_text(encoding="utf-8"))
    for item in dataset:
        analysis = MockAIClient().analyze_documents(CaseCategory(item["category"]), item["text"])
        assert analysis.company == item["expected"]["company"], item["name"]
        assert analysis.disputed_amount == Decimal(item["expected"]["amount"]), item["name"]
        assert analysis.analysis_provider == "mock"
