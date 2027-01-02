# Systems Architecture, API & AI QA Portfolio

[![Docs & AI QA Quality Gate](https://github.com/ekatmoz88-alt/ai-docs-portfolio/actions/workflows/deploy-docs.yml/badge.svg)](https://github.com/ekatmoz88-alt/ai-docs-portfolio/actions/workflows/deploy-docs.yml)
[![Live Portal](https://img.shields.io/github/actions/workflow/status/ekatmoz88-alt/ai-docs-portfolio/deploy-docs.yml?branch=main&label=Live%20Portal)](https://ekatmoz88-alt.github.io/ai-docs-portfolio/)

Инженерное портфолио, объединяющее **системный анализ**, **документацию как код (Docs-as-Code)** и **верификацию генеративных моделей (AI QA)**.

🌐 **Живой портал документации:** [ekatmoz88-alt.github.io/ai-docs-portfolio](https://ekatmoz88-alt.github.io/ai-docs-portfolio/)

## Структура репозитория

Проект использует **monorepo-структуру**: docs/, specs/, tests/ и src/ находятся в одном репозитории и проходят совместные проверки.

В репозитории поддерживаются **3 спецификации OpenAPI 3.1**: DocFlow AI Sandbox API, Orders API и Consent Registry & Audit API.


- **[`docs/api-architecture/overview.md`](docs/api-architecture/overview.md)** — архитектура 8-модульного портала электронного документооборота, границы доверия, C4- и Sequence-диаграммы (Mermaid).
- **[`specs/docflow-api.yaml`](specs/docflow-api.yaml)** — обезличенный контракт REST API (OpenAPI 3.1, OAuth 2.0) для сценария генерации, проверки человеком (Human-in-the-Loop), подписания ЭП и отправки документа в тестовый шлюз.
- **[`specs/orders-api.yaml`](specs/orders-api.yaml)** — OpenAPI 3.1 спецификация сервиса управления заказами (стандартизированные ошибки RFC 9457, аутентификация по токенам доступа).
- **[specs/consent-registry-api.yaml](specs/consent-registry-api.yaml)** — обезличенный OpenAPI 3.1 контракт двухшагового квотирования, фиксации согласий и аудиторской выгрузки.
- **[docs/api-doc-plugin/](docs/api-doc-plugin/)** и **[docs/api/](docs/api/)** — интерактивные справочники DocFlow AI Sandbox API, Orders API и Consent Registry & Audit API с бейджами HTTP-методов (docusaurus-plugin-openapi-docs).
- **[`docs/ai-qa-verification/claim-pipeline.md`](docs/ai-qa-verification/claim-pipeline.md)** — методика оценки достоверности извлечения фактов (Faithfulness) и классификация дефектов галлюцинаций.
- **Автотесты (`pytest`):**
  - **[`tests/test_ai_claims.py`](tests/test_ai_claims.py)** — детерминированные регрессионные тесты, реализующие **fail-closed** шлюз валидации черновиков ИИ.
  - **[`tests/test_openapi_contract.py`](tests/test_openapi_contract.py)** — проверка структуры, схем и обязательных полей контрактов OpenAPI 3.1.
  - **tests/test_docs_integrity.py** — проверка внутренних Markdown-ссылок, Mermaid-диаграмм и RU/EN-паритета коделябов.
- **[`.github/workflows/deploy-docs.yml`](.github/workflows/deploy-docs.yml)** — CI/CD пайплайн контроля качества: запуск `pytest`, линтинг контрактов через `Spectral`, сборка `Docusaurus` и публикация на GitHub Pages.

## Локальный запуск и проверки

```bash
# Установка зависимостей
npm install

# Проверка контрактов OpenAPI 3.1
npx spectral lint specs/*.yaml

# Запуск автотестов AI QA, контрактов и целостности навигации
pytest -v tests/

# Локальный предпросмотр портала
npm start
```

## Вспомогательные инструменты

scripts/update_portfolio.py — локальная утилита синхронизации карточек портфолио. Она не вызывается GitHub Actions и запускается вручную при обновлении карточек.
