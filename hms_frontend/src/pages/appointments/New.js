import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { createAppointment, getDepartments, getDoctorSchedules, getDoctors, getPatients } from "../../services/appointments";

export default function New() {
  const [form, setForm] = useState({ patient:"", doctor:"", department:"", appointment_type:"routine", scheduled_date:"", scheduled_time:"", duration:30, reason:"", notes:"" });
  const [patients, setPatients] = useState([]);
  const [doctors, setDoctors] = useState([]);
  const [departments, setDepartments] = useState([]);
  const [schedules, setSchedules] = useState([]);
  const [errors, setErrors] = useState({});
  const [globalError, setGlobalError] = useState("");
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  useEffect(()=>{ (async()=>{
    const [p, d, dep] = await Promise.all([getPatients({ is_active: true }), getDoctors(), getDepartments()]);
    setPatients(p.data.results || p.data.data || []);
    setDoctors(d.data.results || d.data.data || []);
    setDepartments(dep.data.results || dep.data.data || []);
  })(); }, []);

  useEffect(()=>{ (async()=>{ if(form.doctor){ const s=await getDoctorSchedules(form.doctor); setSchedules(s.data.data || []);} else setSchedules([]); })(); }, [form.doctor]);

  const submit = async (e) => {
    e.preventDefault();
    const nextErrors = {};
    ["patient","doctor","scheduled_date","scheduled_time"].forEach((f)=>{ if(!String(form[f]||"").trim()) nextErrors[f]=["Required"]; });
    if (Object.keys(nextErrors).length) { setErrors(nextErrors); return; }
    setLoading(true);
    try {
      await createAppointment(form);
      navigate("/appointments");
    } catch (error) {
      if (error.response?.data?.errors) setErrors(error.response.data.errors);
      else setGlobalError(error.response?.data?.message || "Something went wrong");
    } finally { setLoading(false); }
  };

  return <form onSubmit={submit}><h2>Book Appointment</h2>{globalError && <p>{globalError}</p>}
    <label>Patient</label><select value={form.patient} onChange={(e)=>setForm({ ...form, patient:e.target.value })}><option value="">Select patient</option>{patients.map((p)=><option key={p.id} value={p.id}>{p.patient_number} - {p.full_name}</option>)}</select>{errors.patient&&<small>{errors.patient[0]}</small>}
    <label>Doctor</label><select value={form.doctor} onChange={(e)=>setForm({ ...form, doctor:e.target.value })}><option value="">Select doctor</option>{doctors.map((d)=><option key={d.id} value={d.id}>{d.full_name}</option>)}</select>{errors.doctor&&<small>{errors.doctor[0]}</small>}
    <label>Department</label><select value={form.department} onChange={(e)=>setForm({ ...form, department:e.target.value })}><option value="">Select department</option>{departments.map((d)=><option key={d.id} value={d.id}>{d.name}</option>)}</select>
    <label>Type</label><select value={form.appointment_type} onChange={(e)=>setForm({ ...form, appointment_type:e.target.value })}><option value="walk_in">Walk-In</option><option value="routine">Routine</option><option value="follow_up">Follow Up</option><option value="emergency">Emergency</option></select>
    <label>Date</label><input type="date" value={form.scheduled_date} onChange={(e)=>setForm({ ...form, scheduled_date:e.target.value })} />{errors.scheduled_date&&<small>{errors.scheduled_date[0]}</small>}
    <label>Time</label><input type="time" value={form.scheduled_time} onChange={(e)=>setForm({ ...form, scheduled_time:e.target.value })} />{errors.scheduled_time&&<small>{errors.scheduled_time[0]}</small>}
    <label>Duration</label><input type="number" value={form.duration} onChange={(e)=>setForm({ ...form, duration:Number(e.target.value) })} />
    <label>Reason</label><textarea value={form.reason} onChange={(e)=>setForm({ ...form, reason:e.target.value })} />
    <label>Notes</label><textarea value={form.notes} onChange={(e)=>setForm({ ...form, notes:e.target.value })} />
    <h4>Doctor Availability</h4><ul>{schedules.length===0 ? <li>No schedule loaded</li> : schedules.map((s)=><li key={s.id}>Day {s.day_of_week}: {s.start_time} - {s.end_time}</li>)}</ul>
    <button type="submit" disabled={loading}>{loading ? "Saving..." : "Book"}</button>
  </form>;
}
