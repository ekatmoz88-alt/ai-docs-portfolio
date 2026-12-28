from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
SPEC_FILES = (
    ROOT / "specs" / "docflow-api.yaml",
    ROOT / "specs" / "orders-api.yaml",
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
