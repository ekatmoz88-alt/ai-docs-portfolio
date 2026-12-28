import type { SidebarsConfig } from "@docusaurus/plugin-content-docs";

const sidebar: SidebarsConfig = {
  apisidebar: [
    {
      type: "doc",
      id: "api/orders/orders-api",
    },
    {
      type: "category",
      label: "Orders",
      items: [
        {
          type: "doc",
          id: "api/orders/list-orders",
          label: "List the current user's orders",
          className: "api-method get",
        },
        {
          type: "doc",
          id: "api/orders/create-order",
          label: "Create an order",
          className: "api-method post",
        },
        {
          type: "doc",
          id: "api/orders/get-order-by-id",
          label: "Get one of the current user's orders",
          className: "api-method get",
        },
      ],
    },
  ],
};

export default sidebar.apisidebar;
