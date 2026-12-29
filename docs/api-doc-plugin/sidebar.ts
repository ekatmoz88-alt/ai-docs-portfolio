import type { SidebarsConfig } from "@docusaurus/plugin-content-docs";

const sidebar: SidebarsConfig = {
  apisidebar: [
    {
      type: "doc",
      id: "api-doc-plugin/docflow-ai-sandbox-api",
    },
    {
      type: "category",
      label: "Cabinet & Documents",
      collapsed: true,
      items: [
        {
          type: "doc",
          id: "api-doc-plugin/get-user-profile",
          label: "Получить профиль пользователя и статус согласий",
          className: "api-method get",
        },
        {
          type: "doc",
          id: "api-doc-plugin/upload-source-document",
          label: "Загрузить скан или исходный документ в хранилище",
          className: "api-method post",
        },
      ],
    },
    {
      type: "category",
      label: "AI Document Generator",
      collapsed: true,
      items: [
        {
          type: "doc",
          id: "api-doc-plugin/generate-document-draft",
          label: "Сгенерировать черновик документа с помощью ИИ",
          className: "api-method post",
        },
      ],
    },
    {
      type: "category",
      label: "Human Review",
      collapsed: true,
      items: [
        {
          type: "doc",
          id: "api-doc-plugin/review-document-draft",
          label: "Подтвердить или отклонить черновик (Human Review)",
          className: "api-method post",
        },
      ],
    },
    {
      type: "category",
      label: "Digital Signature",
      collapsed: false,
      items: [
        {
          type: "doc",
          id: "api-doc-plugin/sign-document-draft",
          label: "Подписать проверенный черновик электронной подписью",
          className: "api-method post",
        },
      ],
    },
    {
      type: "category",
      label: "Gov Gateway & Audit",
      collapsed: true,
      items: [
        {
          type: "doc",
          id: "api-doc-plugin/submit-document-to-gateway",
          label: "Отправить подписанный документ в тестовый шлюз ведомства",
          className: "api-method post",
        },
        {
          type: "doc",
          id: "api-doc-plugin/list-audit-operations",
          label: "Получить историю операций пользователя",
          className: "api-method get",
        },
      ],
    },
    {
      type: "category",
      label: "Print & Export",
      collapsed: true,
      items: [
        {
          type: "doc",
          id: "api-doc-plugin/render-printable-pdf",
          label: "Сформировать печатную форму документа в формате PDF/A",
          className: "api-method post",
        },
      ],
    },
  ],
};

export default sidebar.apisidebar;
