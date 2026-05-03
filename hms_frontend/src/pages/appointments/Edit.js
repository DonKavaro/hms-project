import React, { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { getAppointment, updateAppointment } from "../../services/appointments";

export default function Edit() {
  const { id } = useParams();
  const [form, setForm] = useState(null);
  const [errors, setErrors] = useState({});
  const [globalError, setGlobalError] = useState("");
  const navigate = useNavigate();

  useEffect(()=>{ (async()=>{ const r = await getAppointment(id); setForm(r.data); })(); }, [id]);
  if (!form) return <p>Loading...</p>;

  const submit = async (e) => {
    e.preventDefault();
    try {
      await updateAppointment(id, form);
      navigate("/appointments");
    } catch (error) {
      if (error.response?.data?.errors) setErrors(error.response.data.errors);
      else setGlobalError(error.response?.data?.message || "Something went wrong");
    }
  };

  return (
    <form onSubmit={submit}>
      <h2>Edit Appointment {form.appointment_number}</h2>
      {globalError && <p>{globalError}</p>}
      <input
        type="date"
        value={form.scheduled_date || ""}
        onChange={(e) => setForm({ ...form, scheduled_date: e.target.value })}
      />
      {errors.scheduled_date && <small>{errors.scheduled_date[0]}</small>}
      <input
        type="time"
        value={form.scheduled_time || ""}
        onChange={(e) => setForm({ ...form, scheduled_time: e.target.value })}
      />
      {errors.scheduled_time && <small>{errors.scheduled_time[0]}</small>}
      <input
        type="number"
        value={form.duration || 30}
        onChange={(e) => setForm({ ...form, duration: Number(e.target.value) })}
      />
      <textarea value={form.reason || ""} onChange={(e) => setForm({ ...form, reason: e.target.value })} />
      <textarea value={form.notes || ""} onChange={(e) => setForm({ ...form, notes: e.target.value })} />
      <button type="submit">Save</button>
    </form>
  );
}
