import re
from decimal import Decimal, InvalidOperation


def verify_ai_draft(source_text: str, ai_payload: dict) -> dict:
    """Fail-closed validator for a draft payload using deterministic source checks."""
    errors = []

    if ai_payload.get("humanReviewRequired") is not True:
        errors.append("P0_POLICY: humanReviewRequired must be strictly True")

    score = ai_payload.get("confidenceScore", 0.0)
    if isinstance(score, bool) or not isinstance(score, (int, float)) or score < 0.90:
        errors.append(f"P1_LOW_CONFIDENCE: confidenceScore {score} < 0.90")

    fields = ai_payload.get("extractedFields")
    if not isinstance(fields, dict) or not fields:
        errors.append("P0_EMPTY_FIELDS: extractedFields must not be empty")
        return {"passed": False, "errors": errors}

    taxpayer_id = str(fields.get("taxpayerId", ""))
    if not re.fullmatch(r"\d{10}|\d{12}", taxpayer_id):
        errors.append(f"P0_FORMAT: invalid taxpayerId format {taxpayer_id!r}")
    elif not re.search(rf"(?<!\d){re.escape(taxpayer_id)}(?!\d)", source_text):
        errors.append(f"P0_HALLUCINATION: taxpayerId {taxpayer_id} not found in source")

    declaration_year = fields.get("declarationYear")
    if declaration_year is not None:
        year_text = str(declaration_year)
        if not re.fullmatch(r"\d{4}", year_text):
            errors.append(f"P0_FORMAT: invalid declarationYear format {declaration_year!r}")
        elif not re.search(rf"(?<!\d){re.escape(year_text)}(?!\d)", source_text):
            errors.append(f"P0_HALLUCINATION: declarationYear {year_text} not found in source")

    amount = fields.get("amountRub")
    if amount is not None:
        if isinstance(amount, bool):
            errors.append("P0_FORMAT: amountRub must be numeric, not boolean")
        else:
            try:
                decimal_amount = Decimal(str(amount))
                if not decimal_amount.is_finite() or decimal_amount < 0:
                    raise InvalidOperation
                normalized = format(decimal_amount.quantize(Decimal("0.01")), "f")
                integer_value = format(decimal_amount.quantize(Decimal("1")), "f")
                numeric_value = rf"(?:{re.escape(normalized)}|{re.escape(integer_value)})"
                amount_context = (
                    rf"(?i)(?:сумма(?:\s+налога)?(?:\s+к\s+возврату)?|amount(?:rub)?)"
                    rf"\s*[:：]?\s*(?:₽|руб\.?\s*)?{numeric_value}(?!\d)"
                )
                if not re.search(amount_context, source_text):
                    errors.append(
                        f"P0_HALLUCINATION: amountRub {normalized} not found in amount context"
                    )
            except (InvalidOperation, ValueError):
                errors.append(f"P0_FORMAT: invalid amountRub value {amount!r}")

    return {"passed": len(errors) == 0, "errors": errors}


SAMPLE_SOURCE = (
    "Справка о доходах синтетического субъекта. "
    "ИНН налогоплательщика: 000000000000. "
    "Налоговый период: 2025 год. "
    "Сумма налога к возврату: 15400.00 руб."
)


def test_valid_extraction_passes_gate():
    payload = {
        "draftId": "DRF-2026-8841",
        "status": "pending_review",
        "humanReviewRequired": True,
        "confidenceScore": 0.98,
        "extractedFields": {
            "taxpayerId": "000000000000",
            "declarationYear": 2025,
            "amountRub": 15400.00,
        },
    }
    result = verify_ai_draft(SAMPLE_SOURCE, payload)
    assert result["passed"] is True
    assert result["errors"] == []


def test_hallucinated_taxpayer_id_blocked():
    payload = {
        "humanReviewRequired": True,
        "confidenceScore": 0.95,
        "extractedFields": {"taxpayerId": "770011223344", "amountRub": 15400.00},
    }
    result = verify_ai_draft(SAMPLE_SOURCE, payload)
    assert result["passed"] is False
    assert any("P0_HALLUCINATION: taxpayerId" in err for err in result["errors"])


def test_hallucinated_amount_blocked():
    payload = {
        "humanReviewRequired": True,
        "confidenceScore": 0.94,
        "extractedFields": {"taxpayerId": "000000000000", "amountRub": 99900.00},
    }
    result = verify_ai_draft(SAMPLE_SOURCE, payload)
    assert result["passed"] is False
    assert any("P0_HALLUCINATION: amountRub" in err for err in result["errors"])


def test_year_is_not_accepted_as_tax_amount():
    payload = {
        "humanReviewRequired": True,
        "confidenceScore": 0.95,
        "extractedFields": {
            "taxpayerId": "000000000000",
            "declarationYear": 2025,
            "amountRub": 2025,
        },
    }
    result = verify_ai_draft(SAMPLE_SOURCE, payload)
    assert result["passed"] is False
    assert any("amountRub 2025.00 not found in amount context" in err for err in result["errors"])


def test_bypass_human_review_blocked():
    payload = {
        "humanReviewRequired": False,
        "confidenceScore": 0.99,
        "extractedFields": {"taxpayerId": "000000000000", "amountRub": 15400.00},
    }
    result = verify_ai_draft(SAMPLE_SOURCE, payload)
    assert result["passed"] is False
    assert any("P0_POLICY" in err for err in result["errors"])


def test_hallucinated_declaration_year_blocked():
    payload = {
        "humanReviewRequired": True,
        "confidenceScore": 0.95,
        "extractedFields": {
            "taxpayerId": "000000000000",
            "declarationYear": 2024,
            "amountRub": 15400.00,
        },
    }
    result = verify_ai_draft(SAMPLE_SOURCE, payload)
    assert result["passed"] is False
    assert any("P0_HALLUCINATION: declarationYear" in err for err in result["errors"])


def test_boolean_confidence_score_rejected():
    payload = {
        "humanReviewRequired": True,
        "confidenceScore": True,
        "extractedFields": {"taxpayerId": "000000000000", "amountRub": 15400.00},
    }
    result = verify_ai_draft(SAMPLE_SOURCE, payload)
    assert result["passed"] is False
    assert any("P1_LOW_CONFIDENCE" in err for err in result["errors"])


def test_malformed_amount_rejected_without_exception():
    payload = {
        "humanReviewRequired": True,
        "confidenceScore": 0.95,
        "extractedFields": {"taxpayerId": "000000000000", "amountRub": "not-a-number"},
    }
    result = verify_ai_draft(SAMPLE_SOURCE, payload)
    assert result["passed"] is False
    assert any("P0_FORMAT: invalid amountRub" in err for err in result["errors"])
