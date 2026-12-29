# Systems Architecture, API & AI QA Portfolio

[![Docs & AI QA Quality Gate](https://github.com/actions/workflows/deploy-docs.yml/badge.svg)](https://github.com/actions/workflows/deploy-docs.yml)
[![Live Portal](https://shields.io)](https://github.io)

Инженерное портфолио, объединяющее **системный анализ**, **документацию как код (Docs-as-Code)** и **верификацию генеративных моделей (AI QA)**.

🌐 **Живой портал документации:** [ekatmoz88-alt.github.io/ai-docs-portfolio](https://github.io)

## Структура репозитория

- **[`docs/api-architecture/overview.md`](docs/api-architecture/overview.md)** — архитектура 8-модульного портала электронного документооборота, границы доверия, C4- и Sequence-диаграммы (Mermaid).
- **[`specs/docflow-api.yaml`](specs/docflow-api.yaml)** — обезличенный контракт REST API (OpenAPI 3.1, OAuth 2.0) для сценария генерации, проверки человеком (Human-in-the-Loop), подписания ЭП и отправки документа в тестовый шлюз.
- **[`specs/orders-api.yaml`](specs/orders-api.yaml)** — OpenAPI 3.1 спецификация сервиса управления заказами (стандартизированные ошибки RFC 9457, аутентификация по токенам доступа).
- **[`docs/api-doc-plugin/`](docs/api-doc-plugin/)** — интерактивный справочник эндпоинтов Orders API и Docflow API с бейджами HTTP-методов (`docusaurus-plugin-openapi-docs`).
- **[`docs/ai-qa-verification/claim-pipeline.md`](docs/ai-qa-verification/claim-pipeline.md)** — методика оценки достоверности извлечения фактов (Faithfulness) и классификация дефектов галлюцинаций.
- **Автотесты (`pytest`):**
  - **[`tests/test_ai_claims.py`](tests/test_ai_claims.py)** — детерминированные регрессионные тесты, реализующие **fail-closed** шлюз валидации черновиков ИИ.
  - **[`tests/test_openapi_contract.py`](tests/test_openapi_contract.py)** — проверка структуры, схем и обязательных полей контрактов OpenAPI 3.1.
  - **[`tests/test_docs_integrity.py`](tests/test_docs_integrity.py)** — проверка ссылочной целостности навигации в `sidebars.js` и отсутствия битых путей.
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
