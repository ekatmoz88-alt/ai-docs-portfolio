---
sidebar_position: 1
title: "Codelab: Docs-as-Code & AI QA CI/CD"
---

# Практикум: настройка Evidence-Based CI/CD для документации и AI QA

В этом практикуме показано, как объединить проверку контрактов **OpenAPI 3.1**, тестирование ответов нейросети на галлюцинации (**pytest**) и публикацию портала **Docusaurus** в едином конвейере GitHub Actions.

## Шаг 1. Проектирование правил линтинга API (`.spectral.yaml`)
Чтобы спецификация не деградировала при обновлении эндпоинтов, в корень репозитория добавляется конфигурация **Spectral**:

```yaml
extends: ["spectral:oas"]
rules:
  operation-description: error
  operation-operationId: error
  operation-tags: error
  oas3-valid-schema-example: error
  info-contact: off
```

## Шаг 2. Настройка AI QA Release Gate (`pytest`)
Перед публикацией документации или обновлением промптов запускаются регрессионные тесты `tests/test_ai_claims.py`, которые блокируют сборку при обнаружении:
* расхождений в числовых и идентификационных полях (`P0_HALLUCINATION`);
* попыток обойти подтверждение человеком (`humanReviewRequired != true`);
* падения уверенности модели ниже порога `0.90`.

## Шаг 3. Сборка и публикация в GitHub Actions
Файл `.github/workflows/deploy-docs.yml` выполняет последовательность шлюзов качества (**Quality Gates**):
1. `pytest -v tests/` — проверяет инварианты AI-генератора.
2. `npx spectral lint specs/*.yaml` — валидирует контракт OpenAPI 3.1.
3. `npm run build` — собирает статический сайт и проверяет отсутствие битых ссылок (`onBrokenLinks: "throw"`).
4. `actions/deploy-pages@v4` — публикует собранный артефакт на GitHub Pages при пуше в ветку `main`.
