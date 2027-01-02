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


def test_mermaid_diagrams_syntax():
    """Check all fenced Mermaid blocks for basic structure and sequence-label errors."""
    fence = chr(96) * 3
    fence_re = re.compile(re.escape(fence) + r"mermaid\s*\n(.*?)\n" + re.escape(fence), re.DOTALL | re.IGNORECASE)
    valid_headers = ("sequenceDiagram", "flowchart", "graph", "erDiagram", "C4Context")
    arrow_re = re.compile(r"^\s*[\w.]+(?:-->>|->>|-->|->|--x|-x)\s*[\w.]+:\s*(.*)$")
    found = 0

    for md_file in DOCS_DIR.rglob("*.md"):
        content = md_file.read_text(encoding="utf-8")
        for match in fence_re.finditer(content):
            found += 1
            diagram = match.group(1)
            lines = [line.rstrip() for line in diagram.splitlines() if line.strip()]
            assert lines, f"Empty Mermaid block in {md_file}"
            header = lines[0].strip()
            assert any(header.startswith(item) for item in valid_headers), f"Unsupported Mermaid header {header!r} in {md_file}"

            stack, quote, escaped = [], None, False
            pairs = {")": "(", "]": "[", "}": "{"}
            for line_number, line in enumerate(lines, start=1):
                for char in line:
                    if escaped:
                        escaped = False
                        continue
                    if char == "\\":
                        escaped = True
                        continue
                    if quote:
                        if char == quote:
                            quote = None
                        continue
                    if char in ("'", '"'):
                        quote = char
                    elif char in "([{":
                        stack.append((char, line_number))
                    elif char in ")]}":
                        assert stack and stack[-1][0] == pairs[char], f"Unbalanced {char!r} in {md_file}:{line_number}"
                        stack.pop()
            assert quote is None, f"Unclosed quote in Mermaid block in {md_file}"
            assert not stack, f"Unclosed brackets in Mermaid block in {md_file}: {stack}"

            if header.startswith("sequenceDiagram"):
                for line_number, line in enumerate(lines, start=1):
                    arrow = arrow_re.match(line)
                    if not arrow:
                        continue
                    label = arrow.group(1)
                    assert not re.search(r"(?<!\\)=", label), f"Unescaped '=' in arrow label at {md_file}:{line_number}"
                    assert not re.search(r"<br\s*/?>|\\n", label, re.IGNORECASE), f"Embedded line break in sequence arrow label at {md_file}:{line_number}"

    assert found > 0, "No Mermaid fenced blocks found under docs/"


def test_bilingual_codelabs_parity():
    """Check paired RU/EN codelabs have the same numbered sections and key concepts."""
    codelabs_dir = DOCS_DIR / "codelabs"
    ru_files = [p for p in codelabs_dir.glob("*.md") if not p.name.endswith(".en.md") and not p.stem.endswith("-en")]
    assert ru_files, "No Russian codelab Markdown files found"
    pairs = 0

    for ru_path in ru_files:
        candidates = [ru_path.with_name(ru_path.stem + ".en.md"), ru_path.with_name(ru_path.stem + "-en.md")]
        en_path = next((p for p in candidates if p.is_file()), None)
        assert en_path is not None, f"Missing English pair for {ru_path.name}"

        ru = ru_path.read_text(encoding="utf-8").lower()
        en = en_path.read_text(encoding="utf-8").lower()
        for term in ("spectral", "pytest", "specs/", "github actions", "docusaurus", "openapi 3.1"):
            assert term in ru, f"{ru_path.name} is missing key term: {term}"
            assert term in en, f"{en_path.name} is missing key term: {term}"

        ru_steps = re.findall(r"^##\s+шаг\s+(\d+)\.\s*(.+)$", ru, re.MULTILINE)
        en_steps = re.findall(r"^##\s+step\s+(\d+)\.\s*(.+)$", en, re.MULTILINE)
        assert [n for n, _ in ru_steps] == [n for n, _ in en_steps], f"RU/EN section mismatch: {ru_path.name}"
        assert len(ru_steps) >= 3, f"Expected at least 3 paired steps in {ru_path.name}"

        ru_headings = " ".join(title for _, title in ru_steps)
        en_headings = " ".join(title for _, title in en_steps)
        for topic in ("линтинг", "validator", "сборка", "границ"):
            assert topic in ru_headings, f"{ru_path.name} is missing heading topic: {topic}"
        for topic in ("linting", "validation", "building", "boundaries"):
            assert topic in en_headings, f"{en_path.name} is missing heading topic: {topic}"
        pairs += 1

    assert pairs > 0, "No RU/EN codelab pairs were checked"


def test_docs_and_readme_use_specs_directory_name():
    for path in [*DOCS_DIR.rglob("*.md"), ROOT / "README.md"]:
        content = path.read_text(encoding="utf-8")
        assert not re.search(r"(?<![A-Za-z0-9_])spec/", content), f"Use specs/ rather than spec/ in {path}"


def test_docusaurus_build_fails_on_broken_links():
    config = (ROOT / "docusaurus.config.js").read_text(encoding="utf-8")
    assert 'onBrokenLinks: "throw"' in config, "Docusaurus must fail on broken links"


def test_pages_deployment_only_on_push_to_main():
    workflow = (ROOT / ".github" / "workflows" / "deploy-docs.yml").read_text(encoding="utf-8")
    expected_condition = "if: github.ref == 'refs/heads/main' && github.event_name == 'push'"
    deploy_job = re.search(r"(?ms)^  deploy:\n(.*?)(?=^  [A-Za-z0-9_-]+:|\Z)", workflow)
    assert deploy_job, "GitHub Pages deploy job is missing"
    assert expected_condition in deploy_job.group(1), "Deploy must run only on push to main"
    artifact_step = re.search(r"(?ms)^      - name: Upload GitHub Pages artifact\n(.*?)(?=^      - name:|\Z)", workflow)
    assert artifact_step and expected_condition in artifact_step.group(1), "Pages artifact upload must also be gated to push on main"
