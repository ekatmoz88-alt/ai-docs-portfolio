---
id: api-generate
title: Сгенерировать черновик ИИ
sidebar_position: 2
---

# Сгенерировать черновик ИИ

    POST https://example.org/documents/generate

Запускает пайплайн извлечения реквизитов и формирования черновика.
Черновик всегда создаётся в статусе `pending_review` — **проверка человеком
(Human Review) обязательна** перед подписанием.

## Request

### Headers

| Заголовок | Тип | Описание |
|---|---|---|
| `Authorization` | string | `Bearer <access_token>` со scope `documents:write` |
| `Content-Type` | string | `application/json` |

### Body Parameters

| Поле | Тип | Обязательное | Описание |
|---|---|---|---|
| `documentType` | string | ✅ | `tax_application` \| `income_certificate` \| `custom_claim` |
| `userId` | string | ✅ | Идентификатор пользователя, формат `^USER-[0-9]+$` |
| `source` | string | ✅ | `uploaded_document` \| `profile_data` \| `manual_input` |
| `sourceDocumentId` | string | — | Обязателен при `source=uploaded_document` |
| `requestedBy` | string | ✅ | `user` \| `system_workflow` |
| `requireSignature` | boolean | ✅ | Требуется ли подпись после ревью |

## Responses

### `202` — Черновик создан, ожидает проверки человеком

**Schema**

| Поле | Тип | Описание |
|---|---|---|
| `draftId` | string | Идентификатор черновика |
| `status` | string | `pending_review` \| `ready_for_signature` \| `rejected` \| `signed` \| `sent_to_agency` |
| `humanReviewRequired` | boolean | Всегда `true` — контракт гарантирует контур проверки |
| `confidenceScore` | number | Уверенность модели, `0..1` |
| `extractedFields` | object | Извлечённые реквизиты (произвольная структура) |

**Example**

    {
      "draftId": "DRF-2026-8841",
      "status": "pending_review",
      "humanReviewRequired": true,
      "confidenceScore": 0.93,
      "extractedFields": {
        "fullName": "Ivanov Ivan Ivanovich",
        "birthDate": "1951-05-09",
        "documentSeries": "46 01",
        "documentNumber": "123456"
      }
    }

### `401` — Недействительный токен
### `422` — Ошибка валидации (например, отсутствует `sourceDocumentId`)

## Примеры кода

### curl

    curl -X POST "https://example.org/documents/generate" \
      -H "Authorization: Bearer $TOKEN" \
      -H "Content-Type: application/json" \
      -d '{
        "documentType": "income_certificate",
        "userId": "USER-10025",
        "source": "uploaded_document",
        "sourceDocumentId": "DOC-7781",
        "requestedBy": "user",
        "requireSignature": true
      }'

### Python

    import requests

    resp = requests.post(
        "https://example.org/documents/generate",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "documentType": "income_certificate",
            "userId": "USER-10025",
            "source": "uploaded_document",
            "sourceDocumentId": "DOC-7781",
            "requestedBy": "user",
            "requireSignature": True,
        },
    )
    resp.raise_for_status()
    draft = resp.json()
    assert draft["humanReviewRequired"] is True
    print(draft["draftId"], draft["confidenceScore"])

### C#

    using System.Net.Http.Json;

    var payload = new
    {
        documentType = "income_certificate",
        userId = "USER-10025",
        source = "uploaded_document",
        sourceDocumentId = "DOC-7781",
        requestedBy = "user",
        requireSignature = true
    };

    var client = new HttpClient();
    client.DefaultRequestHeaders.Authorization =
        new System.Net.Http.Headers.AuthenticationHeaderValue("Bearer", token);

    var resp = await client.PostAsJsonAsync(
        "https://example.org/documents/generate", payload);
    resp.EnsureSuccessStatusCode();
    var draft = await resp.Content.ReadFromJsonAsync<JsonElement>();
    Console.WriteLine(draft.GetProperty("draftId"));

## Примечание

Данные синтетические (`example.org`, `USER-10025`, `DRF-2026-8841`).
Реальные ведомственные URI и идентификаторы в публичном контракте отсутствуют.