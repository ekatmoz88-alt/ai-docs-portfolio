# Systems Architecture, API & AI QA Portfolio

Инженерное портфолио, объединяющее **системный анализ**, **документацию как код (Docs-as-Code)** и **верификацию генеративных моделей (AI QA)**.

## Что внутри репозитория

* **`docs/api-architecture/overview.md`** — архитектура 8-модульного портала электронного документооборота, границы доверия, C4- и Sequence-диаграммы (Mermaid).
* **`specs/docflow-api.yaml`** — обезличенный контракт REST API (OpenAPI 3.1, OAuth 2.0) для сценария генерации, проверки человеком, подписания ЭП и отправки документа в тестовый шлюз.
* **`docs/ai-qa-verification/claim-pipeline.md`** — методика оценки достоверности извлечения фактов (Faithfulness) и классификация дефектов галлюцинаций.
* **`tests/test_ai_claims.py`** — детерминированные регрессионные автотесты на Python (`pytest`), реализующие fail-closed шлюз валидации черновиков ИИ.
* **`.github/workflows/deploy-docs.yml`** — CI/CD пайплайн: запуск `pytest`, линтинг контрактов через `Spectral`, сборка `Docusaurus` и публикация на GitHub Pages.

## Локальный запуск и проверки

```bash
# Установка зависимостей
npm install

# Проверка контракта OpenAPI 3.1
npx spectral lint specs/docflow-api.yaml

# Запуск автотестов AI QA
pytest -v tests/

# Локальный предпросмотр портала
npm start
```
