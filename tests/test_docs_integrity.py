import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = ROOT / "docs"
API_DOCS = {
    ROOT / "specs" / "docflow-api.yaml": ROOT / "docs" / "api-doc-plugin",
    ROOT / "specs" / "orders-api.yaml": ROOT / "docs" / "api" / "orders",
    ROOT / "specs" / "consent-registry-api.yaml": ROOT / "docs" / "api" / "consent-registry",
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


def test_readme_public_badges_and_portal_use_repository_urls():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    expected_urls = (
        "https://github.com/ekatmoz88-alt/ai-docs-portfolio/actions/workflows/deploy-docs.yml/badge.svg",
        "https://github.com/ekatmoz88-alt/ai-docs-portfolio/actions/workflows/deploy-docs.yml",
        "https://img.shields.io/github/actions/workflow/status/ekatmoz88-alt/ai-docs-portfolio/deploy-docs.yml?branch=main&label=Live%20Portal",
        "https://ekatmoz88-alt.github.io/ai-docs-portfolio/",
    )
    for url in expected_urls:
        assert url in readme, f"README.md is missing expected public URL: {url}"

    forbidden_placeholders = ("https://shields.io", "https://github.io", "https://github.com/actions/")
    for placeholder in forbidden_placeholders:
        assert placeholder not in readme, f"README.md contains placeholder URL: {placeholder}"
