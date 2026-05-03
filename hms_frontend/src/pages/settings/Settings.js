import React from "react";
import { Link, Outlet } from "react-router-dom";

const groups = [
  { title: "Hospital Setup", items: [
    { to: "/settings/hospital/profile", label: "Hospital Profile" },
    { to: "/settings/hospital/departments", label: "Departments" },
    { to: "/settings/hospital/settings", label: "Hospital Settings" }
  ]},
  { title: "Staff Management", items: [
    { to: "/settings/users", label: "Users" },
    { to: "/settings/roles", label: "Roles & Permissions" }
  ]},
  { title: "Clinical Settings", items: [
    { to: "/settings/clinical/services", label: "Services & Procedures" },
    { to: "/settings/clinical/consultation-fees", label: "Consultation Fees" }
  ]},
  { title: "Pharmacy Settings", items: [
    { to: "/settings/pharmacy/drug-categories", label: "Drug Categories" },
    { to: "/settings/pharmacy/suppliers", label: "Suppliers" }
  ]},
  { title: "Billing Settings", items: [
    { to: "/settings/taxes", label: "Taxes" },
    { to: "/settings/discounts", label: "Discounts" },
    { to: "/settings/payment-methods", label: "Payment Methods" }
  ]}
];

export default function Settings() {
  return (
    <div style={{ display: "grid", gridTemplateColumns: "280px 1fr", gap: 24 }}>
      <aside>
        <h2>Settings</h2>
        {groups.map((group) => (
          <details key={group.title} open>
            <summary>{group.title}</summary>
            {group.items.map((item) => (
              <div key={item.to} style={{ margin: "8px 0 8px 16px" }}><Link to={item.to}>{item.label}</Link></div>
            ))}
          </details>
        ))}
      </aside>
      <main><Outlet /></main>
    </div>
  );
}
