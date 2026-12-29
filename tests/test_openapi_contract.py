from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
SPEC_FILES = (
    ROOT / "specs" / "docflow-api.yaml",
    ROOT / "specs" / "orders-api.yaml",
    ROOT / "specs" / "consent-registry-api.yaml",
)
HTTP_METHODS = {"get", "post", "put", "patch", "delete"}


def load_spec(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def operations(spec: dict):
    for path, path_item in spec.get("paths", {}).items():
        for method, operation in path_item.items():
            if method.lower() in HTTP_METHODS:
                yield method.upper(), path, operation


def test_all_api_specs_use_openapi_31():
    for path in SPEC_FILES:
        spec = load_spec(path)
        assert spec["openapi"] == "3.1.0", path.name
        assert spec.get("info", {}).get("title"), path.name
        assert spec.get("info", {}).get("version"), path.name


def test_operations_have_unique_ids_and_documentation():
    for path in SPEC_FILES:
        spec = load_spec(path)
        found = list(operations(spec))
        operation_ids = [operation.get("operationId") for _, _, operation in found]

        assert found, f"No HTTP operations found in {path.name}"
        assert all(operation_ids), f"An operation is missing operationId in {path.name}"
        assert len(operation_ids) == len(set(operation_ids)), (
            f"Duplicate operationId in {path.name}"
        )

        for method, route, operation in found:
            label = f"{path.name}: {method} {route}"
            assert operation.get("summary"), f"Missing summary: {label}"
            assert operation.get("description"), f"Missing description: {label}"
            assert operation.get("tags"), f"Missing tags: {label}"
            responses = operation.get("responses", {})
            assert responses, f"Missing responses: {label}"
            assert any(str(code).startswith("2") for code in responses), (
                f"Missing successful response: {label}"
            )


def test_orders_api_declares_both_authentication_headers():
    spec = load_spec(ROOT / "specs" / "orders-api.yaml")
    schemes = spec["components"]["securitySchemes"]

    assert schemes["apiKeyAuth"]["name"] == "apikey"
    assert schemes["apiKeyAuth"]["in"] == "header"
    assert schemes["bearerAuth"]["type"] == "http"
    assert schemes["bearerAuth"]["scheme"] == "bearer"
    assert {"apiKeyAuth", "bearerAuth"} <= set(spec["security"][0])



def test_consent_registry_api_lifecycle_security_and_anonymization():
    spec = load_spec(ROOT / "specs" / "consent-registry-api.yaml")
    assert spec["openapi"] == "3.1.0"
    assert spec["servers"] == [{"url": "https://example.org", "description": "Anonymized API server."}]

    expected = {
        "/api/v2/projects/{projectId}/pageviews": [
            ("post", "createPageviewGrant", "Quota & Admission", "200"),
        ],
        "/api/v2/projects/{projectId}/consents": [
            ("post", "createConsentRecord", "Consents", "201"),
            ("get", "exportProjectConsents", "Audit & Export", "200"),
        ],
        "/api/v2/projects/{projectId}/consents/{hash}": [
            ("get", "getConsentByHash", "Audit & Export", "200"),
        ],
    }
    assert set(spec["paths"]) == set(expected)
    for route, operations_expected in expected.items():
      for method, operation_id, tag, success_code in operations_expected:
          operation = spec["paths"][route][method]
          assert operation["operationId"] == operation_id
          assert tag in operation["tags"]
          assert success_code in operation["responses"]
          for code in ("400", "401", "403", "404"):
              if code in operation["responses"]:
                  response = operation["responses"][code]
                  if "$ref" in response:
                      response = spec["components"]["responses"][response["$ref"].split("/")[-1]]
                  assert "application/problem+json" in response["content"]
                  assert response["content"]["application/problem+json"]["schema"]["$ref"] == "#/components/schemas/ProblemDetails"
                  example = response["content"]["application/problem+json"]["example"]
                  assert example["status"] == int(code)
                  assert example["type"].startswith("https://example.org/")

    bearer = spec["components"]["securitySchemes"]["BearerAuth"]
    assert bearer["type"] == "http" and bearer["scheme"] == "bearer"
    assert spec["paths"]["/api/v2/projects/{projectId}/consents/{hash}"]["get"]["security"] == [{"BearerAuth": []}]
    assert spec["paths"]["/api/v2/projects/{projectId}/consents"]["get"]["security"] == [{"BearerAuth": []}]

    pageview = spec["components"]["schemas"]["PageviewRequest"]
    assert pageview["required"] == ["event_id", "source"]
    assert pageview["properties"]["event_id"]["format"] == "uuid"
    grant = spec["components"]["schemas"]["PageviewGrantResponse"]["properties"]["data"]["properties"]
    assert {"accepted", "recorded", "duplicate", "grant_id", "grant_expires_at", "usage", "policy"} <= set(grant)
    assert set(spec["components"]["schemas"]["QuotaUsage"]["required"]) == {
        "base_limit", "grace_limit", "effective_limit", "used_views", "remaining_views"
    }
    assert set(spec["components"]["schemas"]["ProjectPolicy"]["required"]) == {"banner_enabled", "cloud_enabled"}

    record = spec["components"]["schemas"]["ConsentRecord"]
    assert set(record["required"]) == {
        "UF_DATE", "UF_IP", "UF_USER_AGENT", "UF_HASH", "UF_CONSENT", "UF_TYPE",
        "UF_URL", "UF_AGREEMENT_VERSION", "UF_AGREEMENT_HASH", "UF_STORAGE_MONTHS", "UF_EXPIRES_AT"
    }
    assert record["properties"]["UF_IP"]["const"] == "192.168.0.0"
    assert record["properties"]["UF_URL"]["const"] == "https://example.org"
    assert record["properties"]["UF_STORAGE_MONTHS"]["const"] == 12
    assert set(record["properties"]["UF_TYPE"]["enum"]) == {"cookie", "personal_data"}
    assert "user_hash" in spec["components"]["schemas"]["PersonalDataConsentCreated"]["properties"]["data"]["required"]
    assert "user_hash" not in spec["components"]["schemas"]["CookieConsentCreated"]["properties"]["data"]["required"]

    serialized = str(spec)
    assert "consent_receipt_hash" not in serialized or "consent_receipt_hash" in (ROOT / "docs/api/consent-registry/overview.md").read_text(encoding="utf-8")
    assert "soglasius" not in serialized.lower()
    assert "S-1410EF" not in serialized
