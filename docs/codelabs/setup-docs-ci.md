---
sidebar_position: 1
title: "Codelab: Docs-as-Code & AI QA CI/CD"
---

# Практикум: настройка Evidence-Based CI/CD для документации и AI QA

В этом практикуме показано, как объединить линтинг контракта **OpenAPI 3.1**, детерминированные регрессионные тесты Python-валидатора AI-черновиков и публикацию портала **Docusaurus** через GitHub Actions.

**Важно:** тесты используют синтетические данные. Они проверяют правила валидатора, но не вызывают реальную LLM и не подтверждают точность её ответов.

## Шаг 1. Настройка правил линтинга API (.spectral.yaml)

В корне репозитория находится конфигурация Spectral:

```yaml
extends: ["spectral:oas"]
rules:
  operation-description: error
  operation-operationId: error
  operation-tags: error
  oas3-valid-schema-example: error
  info-contact: off
```

Версия @stoplight/spectral-cli объявлена в package.json и фиксируется lock-файлом. Запуск линтера:

```bash
npx spectral lint specs/*.yaml --fail-severity=error
```

Spectral проверяет OpenAPI-файл по настроенным правилам. Он не проверяет работу реального API-сервера.

## Шаг 2. Проверка AI draft validator (pytest)

Python-валидатор находится в tests/test_ai_claims.py. Он проверяет переданный payload относительно синтетического исходного текста.

Тесты покрывают:

- наличие ИНН в источнике и допустимый формат из 10 или 12 цифр;
- наличие суммы в исходном тексте;
- наличие declarationYear в исходном тексте, если поле передано;
- обязательное значение humanReviewRequired: true;
- числовой confidenceScore не ниже 0.90;
- отклонение некорректных значений суммы.

Пример запуска:

```bash
pytest -v tests/test_ai_claims.py
```

Операция generateDocumentDraft описана в specs/docflow-api.yaml как POST /documents/generate. Её схема ответа DocumentDraftResponse содержит humanReviewRequired, confidenceScore и extractedFields.

Python-тесты не вызывают эту операцию и не проверяют реальный ответ API. Они проверяют отдельно реализованный валидатор на тестовых данных.

## Шаг 3. Сборка и публикация через GitHub Actions

Workflow расположен в .github/workflows/deploy-docs.yml и выполняет следующие действия:

1. Получает исходный код репозитория.
2. Настраивает Python 3.11 и запускает pytest -v tests/.
3. Настраивает Node.js 20 и устанавливает зависимости через npm ci.
4. Запускает npx spectral lint specs/*.yaml --fail-severity=error.
5. Копирует OpenAPI-файл в статические ресурсы и собирает Docusaurus через npm run build.
6. Только для push в main загружает каталог build/ с помощью actions/upload-pages-artifact@v5.
7. Только для push в main job deploy публикует артефакт с помощью actions/deploy-pages@v5.

В конфигурации Docusaurus включена строгая проверка ссылок: onBrokenLinks: "throw".

Публикация выполняется только для push в main. Pull request и ручной запуск workflow выполняют проверки и сборку, но не публикацию.

## Шаг 4. Границы доказательств

| Проверка | Что подтверждает | Чего не подтверждает |
|---|---|---|
| Spectral | Спецификация проходит настроенные правила линтинга | Соответствие работающему серверу |
| pytest | Валидатор проходит тесты на синтетических примерах | Точность реальной LLM |
| Docusaurus build | Статический сайт собирается; строгая проверка ссылок включена | Корректность backend |
| GitHub Pages deploy | Артефакт сайта опубликован | Работу API или AI-модели |

Таким образом, проект демонстрирует Docs-as-Code, контрактный линтинг, детерминированные проверки валидатора и CI/CD-публикацию документации. Реальная интеграция с LLM и производственным API в рамках этих проверок не заявляется.
