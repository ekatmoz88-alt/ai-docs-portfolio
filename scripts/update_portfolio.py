#!/usr/bin/env python3
"""
Идемпотентное обновление портфолио DocFlow AI Sandbox API.
- docusaurus.config.js: безопасная замена/вставка ссылки на Swagger UI
- specs/docflow-api.yaml: OpenAPI 3.1 (валидация парсером)
- static/docflow-api.yaml: копия для GitHub Pages
- static/api-reference.html: Swagger UI
Повторный запуск не создаёт дубликатов.
"""
import shutil
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent


def write_if_changed(path: Path, content: str) -> bool:
    if path.exists() and path.read_text(encoding="utf-8") == content:
        print(f"[SKIP] {path} уже актуален")
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    print(f"[OK] {path} записан")
    return True


def update_docusaurus_config() -> bool:
    cfg = BASE / "docusaurus.config.js"
    if not cfg.exists():
        print(f"[ERROR] {cfg} не найден — это не корень Docusaurus?")
        return False

    content = cfg.read_text(encoding="utf-8")
    target = 'href: "pathname:///ai-docs-portfolio/api-reference.html"'
    label = "Swagger UI (OpenAPI 3.1)"

    if target in content and label in content:
        print("[OK] docusaurus.config.js уже обновлён (идемпотентность)")
        return False

    content = content.replace(
        'href: "/ai-docs-portfolio/api-reference.html"', target
    )
    content = content.replace("API Reference (OpenAPI 3.1)", label)

    anchor = '{ to: "/api-architecture/overview", label: "API & Architecture", position: "left" },'
    new_item = (
        '\n        { href: "pathname:///ai-docs-portfolio/api-reference.html", '
        'label: "Swagger UI (OpenAPI 3.1)", position: "left" },'
    )
    if anchor in content and new_item.strip() not in content:
        content = content.replace(anchor, anchor + new_item, 1)

    if content.count("api-reference.html") > 1:
        print("[ERROR] После правки >1 вхождения api-reference.html — откат.")
        return False

    cfg.write_text(content, encoding="utf-8")
    print("[OK] docusaurus.config.js обновлён")
    return True


SPEC = """openapi: 3.1.0
info:
  title: DocFlow AI Sandbox API
  version: 1.2.0
  description: >
    Обезличенный REST API контракт 8-модульной платформы документооборота
    с явным разделением ответственности между AI-генератором, проверкой
    человеком (Human Review), изолированным сервисом электронной подписи (ЭП),
    тестовыми шлюзами ведомств, журналом аудита и печатью PDF/A.
servers:
  - url: https://example.org
    description: Демонстрационная песочница (Sandbox)
tags:
  - name: Cabinet & Documents
    description: Модули 1-2. Личный кабинет, профиль субъекта и загрузка исходных документов
  - name: AI Document Generator
    description: Модуль 3. Генерация черновиков и извлечение реквизитов нейросетью
  - name: Human Review
    description: Контур подтверждения или отклонения черновика человеком (Human-in-the-Loop)
  - name: Digital Signature
    description: Модуль 6. Изолированный контур электронной подписи (Mock Crypto)
  - name: Gov Gateway & Audit
    description: Модули 5 и 7. Тестовые шлюзы ведомств и журнал операций
  - name: Print & Export
    description: Модуль 8. Детерминированная подготовка печатных форм PDF/A
paths:
  /users/{userId}/profile:
    get:
      summary: Получить профиль пользователя и статус согласий
      description: Возвращает обезличенные метаданные субъекта из личного кабинета и флаг действующего согласия.
      operationId: getUserProfile
      tags:
        - Cabinet & Documents
      security:
        - OAuth2AuthCode:
            - documents:read
      parameters:
        - name: userId
          in: path
          required: true
          description: Идентификатор пользователя в личном кабинете
          schema:
            type: string
            pattern: "^USER-[0-9]+$"
            example: USER-10025
      responses:
        "200":
          description: Профиль пользователя успешно получен
          content:
            application/json:
              schema:
                $ref: "#/components/schemas/UserProfileResponse"
        "401":
          description: Недействительный токен OAuth 2.0
        "404":
          description: Профиль пользователя не найден
  /documents/upload:
    post:
      summary: Загрузить скан или исходный документ в хранилище
      description: Сохраняет исходный файл (PDF, PNG, JPEG) в изолированное хранилище пользователя.
      operationId: uploadSourceDocument
      tags:
        - Cabinet & Documents
      security:
        - OAuth2AuthCode:
            - documents:write
      requestBody:
        required: true
        content:
          multipart/form-data:
            schema:
              type: object
              required:
                - userId
                - category
                - file
              properties:
                userId:
                  type: string
                  pattern: "^USER-[0-9]+$"
                  example: USER-10025
                category:
                  type: string
                  enum:
                    - identity_scan
                    - income_statement
                    - receipt
                    - other
                  example: income_statement
                file:
                  type: string
                  format: binary
                  description: Бинарный файл исходного документа
      responses:
        "201":
          description: Документ успешно загружен
          content:
            application/json:
              schema:
                $ref: "#/components/schemas/UploadedDocumentResponse"
        "415":
          description: Неподдерживаемый формат файла
  /documents/generate:
    post:
      summary: Сгенерировать черновик документа с помощью ИИ
      description: Запускает пайплайн извлечения реквизитов и формирования черновика в статусе pending_review.
      operationId: generateDocumentDraft
      tags:
        - AI Document Generator
      security:
        - OAuth2AuthCode:
            - documents:write
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: "#/components/schemas/GenerateDocumentRequest"
      responses:
        "202":
          description: Задача на генерацию принята; создан черновик, ожидающий проверки человеком
          content:
            application/json:
              schema:
                $ref: "#/components/schemas/DocumentDraftResponse"
        "401":
          description: Недействительный токен OAuth 2.0
        "422":
          description: Ошибка валидации параметров или отсутствует sourceDocumentId при source=uploaded_document
  /documents/{draftId}/review:
    post:
      summary: Подтвердить или отклонить черновик (Human Review)
      description: Фиксирует решение человека по итогам проверки реквизитов, извлечённых ИИ, перед допуском к ЭП.
      operationId: reviewDocumentDraft
      tags:
        - Human Review
      security:
        - OAuth2AuthCode:
            - documents:write
      parameters:
        - name: draftId
          in: path
          required: true
          description: Идентификатор черновика документа
          schema:
            type: string
            example: DRF-2026-8841
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: "#/components/schemas/ReviewDocumentRequest"
      responses:
        "200":
          description: Результат проверки сохранён
          content:
            application/json:
              schema:
                $ref: "#/components/schemas/ReviewDocumentResponse"
        "409":
          description: Черновик уже проверен или находится в недопустимом состоянии
  /documents/{draftId}/sign:
    post:
      summary: Подписать проверенный черновик электронной подписью
      description: Передаёт хеш документа в изолированный сервис ЭП только после подтверждения проверки пользователем.
      operationId: signDocumentDraft
      tags:
        - Digital Signature
      security:
        - OAuth2AuthCode:
            - signature:sign
      parameters:
        - name: draftId
          in: path
          required: true
          description: Идентификатор черновика документа
          schema:
            type: string
            example: DRF-2026-8841
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: "#/components/schemas/SignDocumentRequest"
      responses:
        "200":
          description: Документ успешно подписан открепленной подписью (CMS/PKCS#7 Mock)
          content:
            application/json:
              schema:
                $ref: "#/components/schemas/SignatureResult"
        "409":
          description: Невозможно подписать документ без пройденного этапа Human Review (статус не ready_for_signature)
  /documents/{draftId}/submit:
    post:
      summary: Отправить подписанный документ в тестовый шлюз ведомства
      description: Формирует транспортный контейнер (документ + ЭП), отправляет в песочницу и записывает событие в аудит.
      operationId: submitDocumentToGateway
      tags:
        - Gov Gateway & Audit
      security:
        - OAuth2AuthCode:
            - documents:write
      parameters:
        - name: draftId
          in: path
          required: true
          description: Идентификатор подписанного документа
          schema:
            type: string
            example: DRF-2026-8841
      responses:
        "200":
          description: Пакет принят тестовым шлюзом, сформирована квитанция и запись аудита
          content:
            application/json:
              schema:
                $ref: "#/components/schemas/SubmissionReceipt"
        "409":
          description: Документ не подписан электронной подписью
  /documents/{draftId}/print:
    post:
      summary: Сформировать печатную форму документа в формате PDF/A
      description: >
        Детерминированно рендерит бланк в архивном формате PDF/A-1b без участия LLM.
        Допустимо только для документов в статусах signed или sent_to_agency.
      operationId: renderPrintablePdf
      tags:
        - Print & Export
      security:
        - OAuth2AuthCode:
            - documents:read
      parameters:
        - name: draftId
          in: path
          required: true
          description: Идентификатор подписанного или отправленного документа
          schema:
            type: string
            example: DRF-2026-8841
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: "#/components/schemas/PrintDocumentRequest"
      responses:
        "200":
          description: Печатная форма PDF/A успешно сформирована
          content:
            application/json:
              schema:
                $ref: "#/components/schemas/PrintDocumentResponse"
        "409":
          description: Печать со штампом ЭП недоступна для неподписанного черновика
  /audit/operations:
    get:
      summary: Получить историю операций пользователя
      description: Возвращает хронологический журнал операций с поддержкой пагинации (limit и offset).
      operationId: listAuditOperations
      tags:
        - Gov Gateway & Audit
      security:
        - OAuth2AuthCode:
            - documents:read
      parameters:
        - name: limit
          in: query
          required: false
          description: Максимальное количество записей на странице
          schema:
            type: integer
            minimum: 1
            maximum: 1000
            default: 100
        - name: offset
          in: query
          required: false
          description: Смещение от начала выборки для постраничной навигации
          schema:
            type: integer
            minimum: 0
            default: 0
      responses:
        "200":
          description: Страница записей журнала аудита
          content:
            application/json:
              schema:
                $ref: "#/components/schemas/AuditLogList"
components:
  securitySchemes:
    OAuth2AuthCode:
      type: oauth2
      flows:
        authorizationCode:
          authorizationUrl: https://example.org/oauth/authorize
          tokenUrl: https://example.org/oauth/token
          scopes:
            documents:read: Чтение профиля, документов, печатной формы и истории операций
            documents:write: Загрузка сканов, генерация черновиков, ревью и отправка в шлюз
            signature:sign: Вызов изолированного сервиса электронной подписи
  schemas:
    UserProfileResponse:
      type: object
      required:
        - userId
        - accountStatus
        - consentGranted
        - consentVersion
        - activeCertificatesCount
      properties:
        userId:
          type: string
        accountStatus:
          type: string
          enum:
            - verified_sandbox
            - unverified
        consentGranted:
          type: boolean
        consentVersion:
          type: string
        activeCertificatesCount:
          type: integer
    UploadedDocumentResponse:
      type: object
      required:
        - sourceDocumentId
        - userId
        - category
        - sha256Checksum
        - uploadedAt
      properties:
        sourceDocumentId:
          type: string
        userId:
          type: string
        category:
          type: string
        sha256Checksum:
          type: string
        uploadedAt:
          type: string
          format: date-time
    GenerateDocumentRequest:
      type: object
      required:
        - documentType
        - userId
        - source
        - requestedBy
        - requireSignature
      properties:
        documentType:
          type: string
          enum:
            - tax_application
            - income_certificate
            - custom_claim
        userId:
          type: string
          pattern: "^USER-[0-9]+$"
        source:
          type: string
          enum:
            - uploaded_document
            - profile_data
            - manual_input
        sourceDocumentId:
          type: string
          description: Обязателен, если source равен uploaded_document
        requestedBy:
          type: string
          enum:
            - user
            - system_workflow
        requireSignature:
          type: boolean
    DocumentDraftResponse:
      type: object
      required:
        - draftId
        - status
        - humanReviewRequired
        - confidenceScore
      properties:
        draftId:
          type: string
        status:
          type: string
          enum:
            - pending_review
            - ready_for_signature
            - rejected
            - signed
            - sent_to_agency
        humanReviewRequired:
          type: boolean
          const: true
        confidenceScore:
          type: number
          minimum: 0
          maximum: 1
        extractedFields:
          type: object
          additionalProperties: true
    ReviewDocumentRequest:
      type: object
      required:
        - decision
      properties:
        decision:
          type: string
          enum:
            - approved
            - rejected
        comment:
          type: string
    ReviewDocumentResponse:
      type: object
      required:
        - draftId
        - decision
        - status
        - reviewedAt
      properties:
        draftId:
          type: string
        decision:
          type: string
          enum:
            - approved
            - rejected
        status:
          type: string
          enum:
            - ready_for_signature
            - rejected
        reviewedAt:
          type: string
          format: date-time
    SignDocumentRequest:
      type: object
      required:
        - userConfirmed
        - certificateThumbprint
      properties:
        userConfirmed:
          type: boolean
          const: true
        certificateThumbprint:
          type: string
    SignatureResult:
      type: object
      required:
        - draftId
        - status
        - signatureId
        - signedAt
      properties:
        draftId:
          type: string
        status:
          type: string
          enum:
            - signed
        signatureId:
          type: string
        signedAt:
          type: string
          format: date-time
    SubmissionReceipt:
      type: object
      required:
        - draftId
        - status
        - gatewayReceiptId
        - auditEventId
      properties:
        draftId:
          type: string
        status:
          type: string
          enum:
            - sent_to_agency
        gatewayReceiptId:
          type: string
        auditEventId:
          type: string
    PrintDocumentRequest:
      type: object
      required:
        - includeSignatureStamp
        - includeGatewayReceipt
        - paperFormat
      properties:
        includeSignatureStamp:
          type: boolean
        includeGatewayReceipt:
          type: boolean
        paperFormat:
          type: string
          enum:
            - A4
    PrintDocumentResponse:
      type: object
      required:
        - draftId
        - printJobId
        - standard
        - downloadUrl
        - expiresAt
      properties:
        draftId:
          type: string
        printJobId:
          type: string
        standard:
          type: string
          enum:
            - PDF/A-1b
        downloadUrl:
          type: string
          format: uri
        expiresAt:
          type: string
          format: date-time
    AuditLogList:
      type: object
      required:
        - total
        - limit
        - offset
        - items
      properties:
        total:
          type: integer
        limit:
          type: integer
        offset:
          type: integer
        items:
          type: array
          items:
            type: object
            required:
              - eventId
              - draftId
              - actor
              - action
              - timestamp
            properties:
              eventId:
                type: string
              draftId:
                type: string
              actor:
                type: string
              action:
                type: string
              timestamp:
                type: string
                format: date-time
"""

HTML = """<!DOCTYPE html>
<html lang="ru">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>DocFlow AI — Swagger UI (OpenAPI 3.1)</title>
  <link rel="stylesheet" href="https://unpkg.com/swagger-ui-dist@5/swagger-ui.css">
  <style>
    body { margin: 0; padding: 0; background: #fafafa; }
    .topbar-custom { background: #1b1b1d; padding: 10px 24px; font-family: system-ui, sans-serif; }
    .topbar-custom a { color: #fff; text-decoration: none; font-weight: 600; font-size: 14px; }
    .topbar-custom a:hover { text-decoration: underline; }
  </style>
</head>
<body>
  <div class="topbar-custom">
    <a href="/ai-docs-portfolio/">← Вернуться в портфолио TechDocs &amp; AI QA</a>
  </div>
  <div id="swagger-ui"></div>
  <script src="https://unpkg.com/swagger-ui-dist@5/swagger-ui-bundle.js"></script>
  <script src="https://unpkg.com/swagger-ui-dist@5/swagger-ui-standalone-preset.js"></script>
  <script>
    window.onload = () => {
      window.ui = SwaggerUIBundle({
        url: "/ai-docs-portfolio/docflow-api.yaml",
        dom_id: "#swagger-ui",
        deepLinking: true,
        presets: [
          SwaggerUIBundle.presets.apis,
          SwaggerUIStandalonePreset
        ],
        layout: "BaseLayout"
      });
    };
  </script>
</body>
</html>
"""


def validate_openapi(path: Path) -> bool:
    try:
        import yaml
    except ImportError:
        print("[WARN] pyyaml не установлен — пропускаю парсинг YAML")
        return True
    try:
        spec = yaml.safe_load(path.read_text(encoding="utf-8"))
    except Exception as e:
        print(f"[ERROR] YAML не парсится: {e}")
        return False
    for field in ("openapi", "info", "paths"):
        if field not in spec:
            print(f"[ERROR] Нет поля '{field}'")
            return False
    if not str(spec["openapi"]).startswith("3.1"):
        print(f"[ERROR] Версия не 3.1.x: {spec['openapi']}")
        return False
    if "title" not in spec["info"] or "version" not in spec["info"]:
        print("[ERROR] info.title / info.version отсутствуют")
        return False
    if not isinstance(spec["paths"], dict):
        print("[ERROR] paths не объект")
        return False
    print(f"[OK] OpenAPI валиден: {spec['openapi']}, {spec['info']['title']} v{spec['info']['version']}")
    return True


def main():
    print("=" * 60)
    print("Обновление портфолио DocFlow AI Sandbox API")
    print("=" * 60)

    spec_file = BASE / "specs" / "docflow-api.yaml"
    write_if_changed(spec_file, SPEC)

    if not validate_openapi(spec_file):
        print("[ERROR] Валидация не пройдена — docusaurus.config.js НЕ трогаю.")
        sys.exit(1)

    static_spec = BASE / "static" / "docflow-api.yaml"
    if not static_spec.exists() or static_spec.read_text(encoding="utf-8") != SPEC:
        shutil.copy2(spec_file, static_spec)
        print(f"[OK] {static_spec} скопирован")
    else:
        print(f"[SKIP] {static_spec} уже актуален")

    write_if_changed(BASE / "static" / "api-reference.html", HTML)
    update_docusaurus_config()

    print("\nГотово. Дальше:")
    print("  npx @stoplight/spectral-cli lint specs/docflow-api.yaml")
    print("  npm run build")
    print("  git add -A && git commit -m 'feat: OpenAPI 3.1 + Swagger UI (NDA-safe)' && git push origin main")


if __name__ == "__main__":
    main()
