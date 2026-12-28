import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = ROOT / "docs"
API_DOCS = {
    ROOT / "specs" / "docflow-api.yaml": ROOT / "docs" / "api-doc-plugin",
    ROOT / "specs" / "orders-api.yaml": ROOT / "docs" / "api" / "orders",
}


def test_generated_api_mdx_files_exist_for_every_spec():
    for spec_path, docs_dir in API_DOCS.items():
        spec = yaml.safe_load(spec_path.read_text(encoding="utf-8"))
        mdx_files = list(docs_dir.glob("*.api.mdx"))
        operations = [
            operation
            for path_item in spec.get("paths", {}).values()
            for method, operation in path_item.items()
            if method.lower() in {"get", "post", "put", "patch", "delete"}
        ]
        assert len(mdx_files) == len(operations), (
            f"{spec_path.name}: expected {len(operations)} generated .api.mdx files, "
            f"found {len(mdx_files)} in {docs_dir}"
        )


def test_no_broken_relative_markdown_links():
    link_re = re.compile(r"\[[^\]]+\]\(([^)#\s]+)")
    for md_file in DOCS_DIR.rglob("*.md*"):
        text = md_file.read_text(encoding="utf-8")
        for link in link_re.findall(text):
            if link.startswith(("http://", "https://", "pathname://", "mailto:", "/")):
                continue
            target = (md_file.parent / link).resolve()
            assert target.exists(), f"Broken relative link '{link}' in {md_file}"
