import React from "react";
import { Link, Outlet } from "react-router-dom";

export default function MainLayout() {
  return (
    <div style={{ display: "grid", gridTemplateColumns: "260px 1fr", minHeight: "100vh" }}>
      <aside style={{ borderRight: "1px solid #ddd", padding: 16 }}>
        <h3>HMS</h3>
        <nav style={{ display: "grid", gap: 8 }}>
          <Link to="/">Dashboard</Link>
          <Link to="/patients">Patients</Link>
          <Link to="/appointments">Appointments</Link>
          <Link to="/clinical">Clinical</Link>
          <Link to="/clinical/prescriptions">Prescriptions</Link>
          <Link to="/pharmacy">Pharmacy</Link>
          <Link to="/pharmacy/dispense">Dispense</Link>
          <Link to="/pharmacy/new-dispensing">New Dispensing</Link>
          <Link to="/laboratory">Laboratory</Link>
          <Link to="/wards">Wards</Link>
          <Link to="/billing">Billing</Link>
          <Link to="/reports">Reports</Link>
          <Link to="/settings">Settings</Link>
        </nav>
      </aside>
      <main style={{ padding: 20 }}><Outlet /></main>
    </div>
  );
}
