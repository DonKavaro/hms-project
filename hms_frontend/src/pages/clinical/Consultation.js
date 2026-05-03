import React, { useEffect, useState } from "react";
import { addConsultationVital, closeConsultation, createConsultation, getAppointments, getConsultationVitals, getConsultations, getDoctors, getPatients, getPatientVitals } from "../../services/clinical";

export default function Consultation() {
  const [consultations, setConsultations] = useState([]);
  const [patients, setPatients] = useState([]);
  const [doctors, setDoctors] = useState([]);
  const [appointments, setAppointments] = useState([]);
  const [selectedId, setSelectedId] = useState("");
  const [selectedPatientId, setSelectedPatientId] = useState("");
  const [patientVitals, setPatientVitals] = useState([]);
  const [consultationVitals, setConsultationVitals] = useState([]);
  const [globalError, setGlobalError] = useState("");
  const [form, setForm] = useState({ patient:"", doctor:"", appointment:"", chief_complaint:"", history_of_present_illness:"", examination_notes:"", diagnosis:"", plan:"", consultation_fee:"0.00" });
  const [vitalForm, setVitalForm] = useState({ patient_vital:"", recorded_notes:"" });

  const load = async () => {
    try {
      const [c, p, d, a] = await Promise.all([
        getConsultations({}),
        getPatients({ is_active: true }),
        getDoctors(),
        getAppointments({ status: "in_progress" }),
      ]);
      setConsultations(c.data.results || c.data.data || []);
      setPatients(p.data.results || p.data.data || []);
      setDoctors(d.data.results || d.data.data || []);
      setAppointments(a.data.results || a.data.data || []);
    } catch (error) {
      setGlobalError(error.response?.data?.message || "Something went wrong");
    }
  };

  useEffect(()=>{ load(); }, []);

  useEffect(()=>{ (async()=>{
    if (!selectedId) { setConsultationVitals([]); return; }
    const r = await getConsultationVitals(selectedId);
    setConsultationVitals(r.data.data || []);
  })(); }, [selectedId]);

  useEffect(()=>{ (async()=>{
    if (!selectedPatientId) { setPatientVitals([]); return; }
    const r = await getPatientVitals(selectedPatientId);
    setPatientVitals(r.data.data || []);
  })(); }, [selectedPatientId]);

  return <div><h2>Consultations</h2>{globalError && <p>{globalError}</p>}
    <h3>Start Consultation</h3>
    <div><select value={form.patient} onChange={(e)=>setForm({ ...form, patient:e.target.value })}><option value="">Select patient</option>{patients.map((p)=><option key={p.id} value={p.id}>{p.patient_number} - {p.full_name}</option>)}</select>
      <select value={form.doctor} onChange={(e)=>setForm({ ...form, doctor:e.target.value })}><option value="">Select doctor</option>{doctors.map((d)=><option key={d.id} value={d.id}>{d.full_name}</option>)}</select>
      <select value={form.appointment} onChange={(e)=>setForm({ ...form, appointment:e.target.value })}><option value="">Link appointment (optional)</option>{appointments.map((a)=><option key={a.id} value={a.id}>{a.appointment_number}</option>)}</select>
      <textarea placeholder="Chief Complaint" value={form.chief_complaint} onChange={(e)=>setForm({ ...form, chief_complaint:e.target.value })} />
      <textarea placeholder="History" value={form.history_of_present_illness} onChange={(e)=>setForm({ ...form, history_of_present_illness:e.target.value })} />
      <textarea placeholder="Examination" value={form.examination_notes} onChange={(e)=>setForm({ ...form, examination_notes:e.target.value })} />
      <textarea placeholder="Diagnosis" value={form.diagnosis} onChange={(e)=>setForm({ ...form, diagnosis:e.target.value })} />
      <textarea placeholder="Plan" value={form.plan} onChange={(e)=>setForm({ ...form, plan:e.target.value })} />
      <input type="number" step="0.01" value={form.consultation_fee} onChange={(e)=>setForm({ ...form, consultation_fee:e.target.value })} />
      <button onClick={async()=>{ if(!form.patient || !form.doctor){ setGlobalError("Patient and Doctor are required"); return; } await createConsultation(form); setGlobalError(""); load(); }}>Create Consultation</button>
    </div>

    <h3>Consultation List</h3>
    <table><thead><tr><th>Number</th><th>Patient</th><th>Doctor</th><th>Status</th><th>Started</th><th>Actions</th></tr></thead><tbody>
      {consultations.length===0 ? <tr><td colSpan="6">No consultations</td></tr> : consultations.map((c)=><tr key={c.id}><td>{c.consultation_number}</td><td>{c.patient_name}</td><td>{c.doctor_name}</td><td>{c.status}</td><td>{c.started_at}</td><td><button onClick={()=>{setSelectedId(String(c.id));setSelectedPatientId(String(c.patient || ""));}}>Vitals</button><button onClick={async()=>{ await closeConsultation(c.id); load(); }}>Close</button></td></tr>)}
    </tbody></table>

    {selectedId && <div><h4>Consultation Vitals</h4>
      <select value={vitalForm.patient_vital} onChange={(e)=>setVitalForm({ ...vitalForm, patient_vital:e.target.value })}><option value="">Select patient vital record</option>{patientVitals.map((v)=><option key={v.id} value={v.id}>{v.recorded_at} - Temp {v.temperature || "-"}</option>)}</select>
      <textarea placeholder="Notes" value={vitalForm.recorded_notes} onChange={(e)=>setVitalForm({ ...vitalForm, recorded_notes:e.target.value })} />
      <button onClick={async()=>{ await addConsultationVital(selectedId, vitalForm); const r = await getConsultationVitals(selectedId); setConsultationVitals(r.data.data || []); }}>Add Vital Link</button>
      <ul>{consultationVitals.map((v)=> <li key={v.id}>{v.recorded_notes || "No notes"}</li>)}</ul>
    </div>}
  </div>;
}
