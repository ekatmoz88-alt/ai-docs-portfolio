---
id: api-guides-index
title: API Guides
sidebar_position: 1
---

# DocFlow AI — руководство по API

Обезличенный REST-контракт платформы документооборота. Каждая страница описывает
один эндпоинт: параметры запроса, схему ответа и готовые примеры кода.

> Интерактивная проверка доступна в [Swagger UI](pathname:///ai-docs-portfolio/api-reference.html).

## Эндпоинты

| Метод | Путь | Модуль |
|---|---|---|
| `GET` | `/users/{userId}/profile` | Cabinet & Documents |
| `POST` | `/documents/upload` | Cabinet & Documents |
| `POST` | `/documents/generate` | AI Document Generator |
| `POST` | `/documents/{draftId}/review` | Human Review |
| `POST` | `/documents/{draftId}/sign` | Digital Signature |
| `POST` | `/documents/{draftId}/submit` | Gov Gateway & Audit |
| `POST` | `/documents/{draftId}/print` | Print & Export |
| `GET` | `/audit/operations` | Gov Gateway & Audit |

## Аутентификация

Все запросы используют OAuth 2.0 (Authorization Code) с тремя scope'ами:

- `documents:read` — чтение профиля, документов, печатной формы, истории
- `documents:write` — загрузка, генерация, ревью, отправка в шлюз
- `signature:sign` — вызов изолированного сервиса ЭП