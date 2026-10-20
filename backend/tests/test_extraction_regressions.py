from decimal import Decimal
from types import SimpleNamespace
import sys

import pytest

from app.models.case import CaseCategory
from app.services.ai import MockAIClient, OpenAIClient, _first_amount, _dates


@pytest.mark.parametrize('text,expected', [
    ('Total: $1,250.00', Decimal('1250.00')),
    ('Total: $1,000,250.5', Decimal('1000250.5')),
    ('Total: $1250.00.', Decimal('1250.00')),
    ('Total: $ 0.00', Decimal('0.00')),
    ('Total: $12,50.00', None),
    ('Total: $12.345', None),
    ('Total: $-25.00', None),
    ('No amount provided', None),
])
def test_currency_formats(text, expected):
    assert _first_amount(text) == expected


def test_invalid_calendar_date_does_not_break_extraction():
    assert [str(item['date']) for item in _dates('2026-02-30 then 2026-03-01')] == ['2026-03-01']


def test_provider_failure_reports_mock_fallback_without_error_details(monkeypatch):
    def fail(**kwargs):
        raise RuntimeError('sensitive upstream details')
    monkeypatch.setitem(sys.modules, 'openai', SimpleNamespace(OpenAI=fail))
    result = OpenAIClient(SimpleNamespace(openai_api_key='test-only')).analyze_documents(
        CaseCategory.refund, 'Receipt from BrightMart. Amount: $1,250.00.'
    )
    assert result.analysis_provider == 'mock'
    assert result.fallback_reason == 'RuntimeError'
    assert 'sensitive' not in result.model_dump_json()
    assert result.disputed_amount == Decimal('1250.00')


def test_provider_metadata_cannot_be_spoofed_by_model(monkeypatch):
    result = MockAIClient().analyze_documents(CaseCategory.refund, 'Receipt from BrightMart.')
    payload = result.model_dump_json()
    fake = SimpleNamespace(responses=SimpleNamespace(create=lambda **kwargs: SimpleNamespace(output_text=payload)))
    monkeypatch.setitem(sys.modules, 'openai', SimpleNamespace(OpenAI=lambda **kwargs: fake))
    analysis = OpenAIClient(SimpleNamespace(openai_api_key='test-only', openai_model='test-only')).analyze_documents(
        CaseCategory.refund, 'Receipt from BrightMart.'
    )
    assert analysis.analysis_provider == 'openai'
    assert analysis.fallback_reason is None


def test_provenance_survives_case_reload(client):
    case_id = client.post('/cases', json={'title': 'Refund case', 'category': 'refund'}).json()['id']
    uploaded = client.post(f'/cases/{case_id}/documents', files={'file': ('receipt.txt', b'Receipt from BrightMart. Amount: $1,250.00.', 'text/plain')})
    assert uploaded.status_code == 200
    assert uploaded.json()['analysis_provider'] == 'mock'
    reloaded = client.get(f'/cases/{case_id}').json()
    assert reloaded['analysis_provider'] == 'mock'
    assert reloaded['disputed_amount'] == '1250.00'


def test_missing_key_is_explicit(monkeypatch):
    import app.services.ai as ai
    monkeypatch.setattr(ai, 'get_settings', lambda: SimpleNamespace(ai_provider='openai', openai_api_key=None))
    result = ai.get_ai_client().analyze_documents(CaseCategory.refund, 'Receipt from BrightMart.')
    assert result.analysis_provider == 'mock'
    assert result.fallback_reason == 'missing_api_key'
