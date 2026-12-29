import type { SidebarsConfig } from "@docusaurus/plugin-content-docs";

const sidebar: SidebarsConfig = {
  apisidebar: [
    {
      type: "doc",
      id: "api/consent-registry/overview",
      label: "Overview",
    },
    {
      type: "doc",
      id: "api/consent-registry/consent-registry-audit-api",
    },
    {
      type: "category",
      label: "Quota & Admission",
      items: [
        {
          type: "doc",
          id: "api/consent-registry/create-pageview-grant",
          label: "Register a pageview and issue a quota grant",
          className: "api-method post",
        },
      ],
    },
    {
      type: "category",
      label: "Consents",
      items: [
        {
          type: "doc",
          id: "api/consent-registry/create-consent-record",
          label: "Create a consent receipt",
          className: "api-method post",
        },
      ],
    },
    {
      type: "category",
      label: "Audit & Export",
      items: [
        {
          type: "doc",
          id: "api/consent-registry/export-project-consents",
          label: "Export all consent records for a project",
          className: "api-method get",
        },
        {
          type: "doc",
          id: "api/consent-registry/get-consent-by-hash",
          label: "Retrieve a consent record by receipt hash",
          className: "api-method get",
        },
      ],
    },
  ],
};

export default sidebar.apisidebar;
