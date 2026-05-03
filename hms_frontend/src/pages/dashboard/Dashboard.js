import React, { useEffect, useState } from "react";
import { getDashboard } from "../../services/dashboard";

export default function Dashboard() {
  const [stats, setStats] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    (async () => {
      try {
        const r = await getDashboard();
        setStats(r.data.data);
      } catch (e) {
        setError(e.response?.data?.message || "Failed to load dashboard");
      }
    })();
  }, []);

  if (error) return <p>{error}</p>;
  if (!stats) return <p>Loading dashboard...</p>;

  return (
    <div>
      <h2>Hospital Dashboard</h2>
      <p>Total Patients: {stats.total_patients}</p>
      <p>New Patients Today: {stats.new_patients_today}</p>
      <p>New Patients This Month: {stats.new_patients_month}</p>
      <p>Outpatient: {stats.patients_by_type.outpatient}</p>
      <p>Inpatient: {stats.patients_by_type.inpatient}</p>
      <p>Emergency: {stats.patients_by_type.emergency}</p>
    </div>
  );
}
