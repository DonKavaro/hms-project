import React, { useEffect, useState } from "react";
import { getHospitalSettings, updateHospitalSettings } from "../../../services/hospital";

export default function HospitalSettings() {
  const [form, setForm] = useState({});
  const [globalError, setGlobalError] = useState("");

  useEffect(() => { (async () => {
    const r = await getHospitalSettings();
    setForm(r.data.data);
  })(); }, []);

  const onSubmit = async (e) => {
    e.preventDefault();
    try {
      await updateHospitalSettings(form);
      setGlobalError("Saved successfully");
    } catch (error) {
      setGlobalError(error.response?.data?.message || "Something went wrong");
    }
  };

  return <form onSubmit={onSubmit}><h3>Hospital Settings</h3>{globalError && <p>{globalError}</p>}
    <input placeholder="Currency Code" value={form.currency_code || ""} onChange={(e) => setForm({ ...form, currency_code: e.target.value.trim() })} />
    <input placeholder="Currency Symbol" value={form.currency_symbol || ""} onChange={(e) => setForm({ ...form, currency_symbol: e.target.value.trim() })} />
    <input placeholder="Timezone" value={form.timezone || ""} onChange={(e) => setForm({ ...form, timezone: e.target.value.trim() })} />
    <input placeholder="Appointment Duration" type="number" value={form.appointment_duration || 30} onChange={(e) => setForm({ ...form, appointment_duration: Number(e.target.value) })} />
    <button type="submit">Save</button>
  </form>;
}
