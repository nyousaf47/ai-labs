import pytest
from pydantic import ValidationError

from models import Triage


def test_valid_json():
    result = Triage.model_validate_json(
        '{"category": "billing", "urgency": "high", "summary": "Charged twice."}'
    )
    assert result.category == "billing"
    assert result.urgency == "high"


def test_bad_category():
    with pytest.raises(ValidationError):
        Triage.model_validate_json(
            '{"category": "payment", "urgency": "high", "summary": "Charged twice."}'
        )


def test_missing_field():
    with pytest.raises(ValidationError):
        Triage.model_validate_json('{"category": "billing", "urgency": "high"}')


def test_extra_field():
    with pytest.raises(ValidationError):
        Triage.model_validate_json(
            '{"category": "billing", "urgency": "high", "summary": "Charged twice.", "reply": "Sorry!"}'
        )
