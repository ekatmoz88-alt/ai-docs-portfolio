---
title: Consent Registry & Audit API
---

# Consent Registry & Audit API

Обезличенный контракт жизненного цикла согласия: сначала система проверяет квоту и выдаёт одноразовый допуск, затем принимает согласие и формирует квитанцию для аудита.

## Двухшаговая защита квоты

1. Клиент отправляет `POST /api/v2/projects/{projectId}/pageviews` с UUID события `event_id` и источником `cdn`.
2. Сервис проверяет квоту и возвращает `grant_id` с ограниченным сроком действия. Повтор с тем же `event_id` позволяет безопасно обработать повторную доставку события.
3. Клиент передаёт `grant_id` в `POST /api/v2/projects/{projectId}/consents`.
4. Сервис проверяет одноразовый допуск, фиксирует согласие и возвращает хэш квитанции.

Такой порядок не позволяет создавать записи согласий без предварительно принятого события pageview. Сам `grant_id` — временный пропуск, а не идентификатор записи согласия.

## Два разных хэша

- **`UF_HASH` / `hash`** — идентификатор конкретной записи согласия. Его можно использовать для получения записи через `GET .../consents/{hash}`. В браузере имя cookie для квитанции — `consent_receipt_hash`.
- **`user_hash`** — контрольный HMAC-хэш введённых персональных данных. Он возвращается только для типа `personal_data`, нужен для контроля целостности и не является идентификатором записи. Исходные значения персональных данных не сохраняются сервисом.

Не следует подменять один хэш другим: для поиска записи используется `UF_HASH`, а не `user_hash`.

## Состав аудиторской записи

| Поле | Назначение |
| --- | --- |
| `UF_DATE` | Дата и время фиксации согласия. |
| `UF_IP` | Маскированный IP-адрес. В примерах используется `192.168.0.0`. |
| `UF_USER_AGENT` | User-Agent браузера или клиента. |
| `UF_HASH` | Уникальный идентификатор записи согласия. |
| `UF_CONSENT` | Содержимое согласия: категории cookie либо параметры обработки персональных данных. |
| `UF_TYPE` | Тип записи: `cookie` или `personal_data`. |
| `UF_URL` | URL страницы, на которой получено согласие. |
| `UF_AGREEMENT_VERSION` | Версия текста соглашения, показанного пользователю. |
| `UF_AGREEMENT_HASH` | Контрольный хэш версии текста соглашения. |
| `UF_STORAGE_MONTHS` | Срок хранения записи в месяцах. В примере — `12`. |
| `UF_EXPIRES_AT` | Дата и время окончания срока хранения записи. |

## Получение аудиторских данных

Обе операции чтения требуют JWT Bearer:

- `GET /api/v2/projects/{projectId}/consents/{hash}` возвращает одну запись плоским JSON-объектом.
- `GET /api/v2/projects/{projectId}/consents` возвращает полную выгрузку в формате `{ count, items }`.

Ошибки оформляются как `application/problem+json` по RFC 9457. Все серверы, URL и ссылки на типы проблем в этой демонстрационной спецификации используют домен `https://example.org`.

## Sequence Diagram: End-to-End Consent Lifecycle

Диаграмма показывает полный путь от проверки квоты до чтения аудиторских данных. Все идентификаторы и хэши в ней синтетические; исходные персональные данные не попадают в постоянное хранилище.

```mermaid
sequenceDiagram
    autonumber
    actor Browser as Browser / Client
    participant API as Consent Registry API
    participant Quota as Quota Service
    participant Store as Consent Record Store
    participant Audit as Audit Export API

    rect rgb(235, 245, 255)
        Note over Browser,Quota: Phase 1 — Quota Admission
        Browser->>API: POST /api/v2/projects/{projectId}/pageviews
        Note right of Browser: page_url = https://example.org
        API->>Quota: Проверить квоту и event_id
        Quota-->>API: Допуск выдан; grant_id = grant-demo-001
        API-->>Browser: 201 Created + grant_id (одноразовый)
    end

    rect rgb(235, 250, 240)
        Note over Browser,Store: Phase 2 — Consent Persistence
        Browser->>API: POST /api/v2/projects/{projectId}/consents<br/>grant_id = grant-demo-001
        API->>Quota: Проверить grant_id и пометить использованным
        Quota-->>API: grant_id подтверждён; повторное использование запрещено
        Note over API: Замаскировать IP: 192.168.0.0
        Note over API: Вычислить HMAC user_hash из временных входных ПДн
        Note over API: Исходные ПДн не сохранять
        API->>Store: Сохранить метаданные согласия и UF_HASH = sha256:demo-a91c
        Note right of Store: user_hash = hmac:demo-7f2b вычислен для контроля<br/>Исходные ПДн не сохраняются
        Store-->>API: Запись сохранена
        API-->>Browser: 201 Created + hash = sha256:demo-a91c
        API-->>Browser: Set-Cookie: consent_receipt_hash=sha256:demo-a91c
    end

    rect rgb(250, 245, 235)
        Note over Browser,Audit: Phase 3 — Audit & Export
        Browser->>Audit: GET /api/v2/projects/{projectId}/consents/sha256:demo-a91c
        Note right of Browser: Authorization: Bearer <JWT>
        Audit->>Store: Найти запись по UF_HASH
        Store-->>Audit: Одна запись согласия
        Audit-->>Browser: 200 OK — плоский JSON-объект записи

        Browser->>Audit: GET /api/v2/projects/{projectId}/consents
        Note right of Browser: Authorization: Bearer <JWT>
        Audit->>Store: Получить доступные записи проекта
        Store-->>Audit: Список записей
        Audit-->>Browser: 200 OK — {count, items[]}
    end
```

## Границы хранения данных

Контракт демонстрирует хранение доказательства факта согласия и технических метаданных. Для `personal_data` контактные поля в запросе являются временными входными значениями и должны быть удалены после указанного срока взаимодействия; исходные значения не включаются в сохраняемую запись. `user_hash` не позволяет трактовать запись как хранилище персональных данных.
