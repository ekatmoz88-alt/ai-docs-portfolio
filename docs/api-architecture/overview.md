---
sidebar_position: 1
---

# Архитектура портала документооборота и AI-генерации

Платформа объединяет **8 функциональных модулей** и разделяет контур вероятностной генерации (LLM) от детерминированных сервисов криптографии и межведомственного обмена.

## Эволюция: Legacy UMMS → DocFlow AI

| Legacy-контур | Целевой подход DocFlow AI |
|---|---|
| SQLite DAL (`CaseProvider.cs`), ручной маппинг | Типизированные контракты OpenAPI 3.1 |
| SOAP/XSD-обмен | Версионируемые API и адаптеры интеграций |
| Извлечение данных из сканов | AI Document Generator + Human Review |
| Локальная печать и криптомодуль | Изолированный сервис подписи + PDF/A |
| Синхронный обмен | Асинхронные статусы + Audit Log |

> Это архитектурное сопоставление Legacy-подхода с целевой концепцией DocFlow AI,
> а не утверждение о выполненной миграции или работающих интеграциях.

## 1. Функциональные модули системы

| Модуль | Назначение | Ключевые ограничения безопасности |
| :--- | :--- | :--- |
| **1. Личный кабинет** | Профиль субъекта, управление согласиями и сессиями OAuth 2.0 | Доступ только по токену с проверкой `userId` |
| **2. Мои документы** | Хранение загруженных сканов, справок, черновиков и квитанций | Изолированное хранилище, версионирование файлов |
| **3. AI Document Generator** | Извлечение реквизитов (OCR/LLM) и сборка черновика заявления | Запрет на прямую отправку без `humanReviewRequired` |
| **4. API Reference** | Спецификация REST API в формате OpenAPI 3.1 | Валидация контрактов через Spectral в CI/CD |
| **5. Гос. интеграции (Mock)** | Адаптеры для тестовых шлюзов ведомств (Sandbox) | Только синтетические данные, явная маркировка среды |
| **6. Электронная подпись** | Формирование открепленной ЭП (CMS/PKCS#7 Mock) | Отдельный микросервис, вызов только после проверки человеком |
| **7. История операций** | Неизменяемый журнал аудита (кто, когда, какое действие выполнил) | Фиксация каждого перехода статуса документа |
| **8. Печать** | Подготовка печатной формы (PDF/A) со штампом визуализации ЭП | Генерация по утвержденному шаблону без участия LLM |

## 2. Контекстная диаграмма системы (C4 System Context)

```mermaid
flowchart TB
    User([Пользователь / Субъект ПДн])
    Portal[Веб-портал и API Gateway<br/>OAuth 2.0 + REST API]
    AI[AI Document Generator<br/>OCR & LLM Extraction]
    Sign[Сервис Электронной Подписи<br/>Изолированный контур ЭП]
    Audit[(История операций<br/>Audit Log & Storage)]
    Gov[Тестовые шлюзы ведомств<br/>Mock Gov Sandbox]

    User -->|1. Загрузка документа и запрос| Portal
    Portal -->|2. Извлечение полей и черновик| AI
    AI -->|3. Черновик + Confidence Score| Portal
    User -->|4. Проверка реквизитов и подтверждение| Portal
    Portal -->|5. Запрос подписи хеша| Sign
    Sign -->|6. Открепленная ЭП| Portal
    Portal -->|7. Пакет: Документ + ЭП| Gov
    Gov -->|8. Квитанция о приеме| Portal
    Portal -.->|Логирование всех событий| Audit
```

## 3. Сквозной сценарий: заявление в налоговую (Sequence Diagram)

```mermaid
sequenceDiagram
    autonumber
    actor User as Пользователь
    participant API as Document API (REST)
    participant AI as AI Document Generator
    participant Sign as Сервис ЭП (Mock Crypto)
    participant Gov as Тестовый шлюз (Sandbox)
    participant Audit as История операций

    User->>API: POST /api/v1/documents/generate (Bearer Token)
    API->>Audit: Запись события: GENERATION_STARTED
    API->>AI: Передача источника (uploaded_document)
    AI-->>API: Черновик DRF-2026-8841 + JSON-поля
    API-->>User: 202 Accepted (status: pending_review)

    Note over User,API: Обязательный этап Human-in-the-Loop
    User->>API: POST /documents/DRF-2026-8841/sign (userConfirmed: true)
    API->>Sign: Запрос на подписание хеша документа
    Sign-->>API: Открепленная подпись SIG-99104
    API->>Audit: Запись события: DOCUMENT_SIGNED
    API-->>User: 200 OK (status: signed)

    User->>API: POST /documents/DRF-2026-8841/submit
    API->>Gov: Отправка пакета (Документ + SIG-99104)
    Gov-->>API: 200 OK (gatewayReceiptId: MOCK-GW-2026-5519)
    API->>Audit: Запись события: SUBMITTED_TO_MOCK_GATEWAY
    API-->>User: 200 OK (status: sent_to_agency)
```
