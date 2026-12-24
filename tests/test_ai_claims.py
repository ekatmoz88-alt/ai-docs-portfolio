import re
import pytest


def verify_ai_draft(source_text: str, ai_payload: dict) -> dict:
    """Fail-closed валидатор черновика документа, сгенерированного ИИ."""
    errors = []

    if ai_payload.get("humanReviewRequired") is not True:
        errors.append("P0_POLICY: humanReviewRequired must be strictly True")

    score = ai_payload.get("confidenceScore", 0.0)
    if not isinstance(score, (int, float)) or score < 0.90:
        errors.append(f"P1_LOW_CONFIDENCE: confidenceScore {score} < 0.90")

    fields = ai_payload.get("extractedFields")
    if not isinstance(fields, dict) or not fields:
        errors.append("P0_EMPTY_FIELDS: extractedFields must not be empty")
        return {"passed": False, "errors": errors}

    taxpayer_id = str(fields.get("taxpayerId", ""))
    if not re.fullmatch(r"\d{10}|\d{12}", taxpayer_id):
        errors.append(f"P0_FORMAT: invalid taxpayerId format {taxpayer_id!r}")
    elif taxpayer_id not in source_text:
        errors.append(f"P0_HALLUCINATION: taxpayerId {taxpayer_id} not found in source")

    amount = fields.get("amountRub")
    if amount is not None:
        normalized_amount = f"{float(amount):.2f}"
        if normalized_amount not in source_text and str(int(float(amount))) not in source_text:
            errors.append(f"P0_HALLUCINATION: amountRub {normalized_amount} not found in source")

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
        "draftId": "DRF-2026-8842",
        "status": "pending_review",
        "humanReviewRequired": True,
        "confidenceScore": 0.95,
        "extractedFields": {
            "taxpayerId": "770011223344",
            "amountRub": 15400.00,
        },
    }
    result = verify_ai_draft(SAMPLE_SOURCE, payload)
    assert result["passed"] is False
    assert any("P0_HALLUCINATION: taxpayerId" in err for err in result["errors"])


def test_hallucinated_amount_blocked():
    payload = {
        "draftId": "DRF-2026-8843",
        "status": "pending_review",
        "humanReviewRequired": True,
        "confidenceScore": 0.94,
        "extractedFields": {
            "taxpayerId": "000000000000",
            "amountRub": 99900.00,
        },
    }
    result = verify_ai_draft(SAMPLE_SOURCE, payload)
    assert result["passed"] is False
    assert any("P0_HALLUCINATION: amountRub" in err for err in result["errors"])


def test_bypass_human_review_blocked():
    payload = {
        "draftId": "DRF-2026-8844",
        "status": "ready_for_signature",
        "humanReviewRequired": False,
        "confidenceScore": 0.99,
        "extractedFields": {
            "taxpayerId": "000000000000",
            "amountRub": 15400.00,
        },
    }
    result = verify_ai_draft(SAMPLE_SOURCE, payload)
    assert result["passed"] is False
    assert any("P0_POLICY" in err for err in result["errors"])
