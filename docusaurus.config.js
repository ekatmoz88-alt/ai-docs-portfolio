// @ts-check
const config = {
  title: "Systems Architecture & AI QA Portfolio",
  tagline: "Docs-as-Code, API Contracts & LLM Verification",
  url: "https://ekatmoz88-alt.github.io",
  baseUrl: "/ai-docs-portfolio/",
  organizationName: "ekatmoz88-alt",
  projectName: "ai-docs-portfolio",
  onBrokenLinks: "throw",
  markdown: {
    mermaid: true,
    hooks: {
      onBrokenMarkdownLinks: "warn",
    },
  },
  themes: ["@docusaurus/theme-mermaid", "docusaurus-theme-openapi-docs"],
  presets: [
    [
      "classic",
      {
        docs: {
          routeBasePath: "/",
          sidebarPath: require.resolve("./sidebars.js"),
          docItemComponent: "@theme/ApiItem",
        },
        blog: false,
        theme: {
          customCss: require.resolve("./src/css/custom.css"),
        },
      },
    ],
  ],
  plugins: [
    [
      "docusaurus-plugin-openapi-docs",
      {
        id: "api",
        docsPluginId: "classic",
        config: {
          docflow: {
            specPath: "specs/docflow-api.yaml",
            outputDir: "docs/api-doc-plugin",
            sidebarOptions: {
              groupPathsBy: "tag",
            },
          },
          orders: {
            specPath: "specs/orders-api.yaml",
            outputDir: "docs/api/orders",
            apiLayout: "modern",
            sidebarOptions: {
              groupPathsBy: "tag",
            },
          },
          consentRegistry: {
            specPath: "specs/consent-registry-api.yaml",
            outputDir: "docs/api/consent-registry",
            apiLayout: "modern",
            sidebarOptions: {
              groupPathsBy: "tag",
            },
          },
        },
      },
    ],
  ],
  themeConfig: {
    docs: {
      sidebar: {
        autoCollapseCategories: true,
        hideable: true,
      },
    },
    api: { authPersistence: false },
    navbar: {
      title: "TechDocs & AI QA",
      items: [
        { to: "/", label: "Обзор", position: "left" },
        { to: "/ci-cd-dashboard", label: "CI/CD Dashboard", position: "left" },
        { to: "/api-architecture/overview", label: "API & Architecture", position: "left" },
        { type: "dropdown", label: "API References", position: "left", items: [
          { to: "/api-doc-plugin/docflow-ai-sandbox-api", label: "DocFlow AI Sandbox API" },
          { to: "/api/orders/orders-api", label: "Orders API" },
          { to: "/api/consent-registry/consent-registry-audit-api", label: "Consent Registry & Audit API" },
        ] },
        { to: "/ai-qa-verification/claim-pipeline", label: "AI QA Verification", position: "left" },
        { to: "/codelabs/setup-docs-ci", label: "Codelabs", position: "left" },
        { type: "dropdown", label: "ADR & Glossary", position: "left", items: [
          { to: "/adr/monorepo-docs-as-code", label: "Architecture Decision Records" },
          { to: "/glossary", label: "Glossary" },
          { to: "/changelog", label: "Changelog" },
        ] },
      ],
    },
  },
};
module.exports = config;
