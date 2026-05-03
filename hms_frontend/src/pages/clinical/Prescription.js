import React, { useEffect, useState } from "react";
import { createConsultationPrescription, getConsultations, getPrescriptions, getServices, setPrescriptionStatus } from "../../services/clinical";

export default function Prescription() {
  const [consultations, setConsultations] = useState([]);
  const [prescriptions, setPrescriptions] = useState([]);
  const [services, setServices] = useState([]);
  const [globalError, setGlobalError] = useState("");
  const [form, setForm] = useState({ consultation:"", notes:"", item_inputs:[{ drug_name:"", dosage:"", frequency:"", duration:"", quantity:1, instructions:"", service:"" }] });

  const load = async () => {
    try {
      const [c, p, s] = await Promise.all([getConsultations({ status: "open" }), getPrescriptions({}), getServices({ is_active: true })]);
      setConsultations(c.data.results || c.data.data || []);
      setPrescriptions(p.data.results || p.data.data || []);
      setServices(s.data.results || s.data.data || []);
    } catch (error) {
      setGlobalError(error.response?.data?.message || "Something went wrong");
    }
  };

  useEffect(()=>{ load(); }, []);

  const updateItem = (idx, key, value) => {
    const next = [...form.item_inputs];
    next[idx] = { ...next[idx], [key]: value };
    setForm({ ...form, item_inputs: next });
  };

  return <div><h2>Prescriptions</h2>{globalError && <p>{globalError}</p>}
    <h3>Create Prescription</h3>
    <select value={form.consultation} onChange={(e)=>setForm({ ...form, consultation:e.target.value })}><option value="">Select consultation</option>{consultations.map((c)=><option key={c.id} value={c.id}>{c.consultation_number} - {c.patient_name}</option>)}</select>
    <textarea placeholder="Prescription notes" value={form.notes} onChange={(e)=>setForm({ ...form, notes:e.target.value })} />
    {form.item_inputs.map((item, idx)=><div key={idx}><select value={item.service} onChange={(e)=>updateItem(idx, "service", e.target.value)}><option value="">Service/Drug (optional)</option>{services.map((s)=><option key={s.id} value={s.id}>{s.code} - {s.name}</option>)}</select><input placeholder="Drug Name" value={item.drug_name} onChange={(e)=>updateItem(idx, "drug_name", e.target.value)} /><input placeholder="Dosage" value={item.dosage} onChange={(e)=>updateItem(idx, "dosage", e.target.value)} /><input placeholder="Frequency" value={item.frequency} onChange={(e)=>updateItem(idx, "frequency", e.target.value)} /><input placeholder="Duration" value={item.duration} onChange={(e)=>updateItem(idx, "duration", e.target.value)} /><input type="number" value={item.quantity} onChange={(e)=>updateItem(idx, "quantity", Number(e.target.value))} /><input placeholder="Instructions" value={item.instructions} onChange={(e)=>updateItem(idx, "instructions", e.target.value)} /></div>)}
    <button onClick={()=>setForm({ ...form, item_inputs:[...form.item_inputs, { drug_name:"", dosage:"", frequency:"", duration:"", quantity:1, instructions:"", service:"" }] })}>Add Item</button>
    <button onClick={async()=>{ if(!form.consultation){ setGlobalError("Consultation is required"); return; } await createConsultationPrescription(form.consultation, { notes: form.notes, item_inputs: form.item_inputs }); setGlobalError(""); load(); }}>Create Prescription</button>

    <h3>Prescription List</h3>
    <table><thead><tr><th>Number</th><th>Status</th><th>Patient</th><th>Doctor</th><th>Issued</th><th>Actions</th></tr></thead><tbody>
      {prescriptions.length===0 ? <tr><td colSpan="6">No prescriptions</td></tr> : prescriptions.map((p)=><tr key={p.id}><td>{p.prescription_number}</td><td>{p.status}</td><td>{p.patient}</td><td>{p.doctor || "-"}</td><td>{p.issued_at}</td><td><button onClick={async()=>{ await setPrescriptionStatus(p.id, "issued"); load(); }}>Mark Issued</button><button onClick={async()=>{ await setPrescriptionStatus(p.id, "dispensed"); load(); }}>Mark Dispensed</button><button onClick={async()=>{ await setPrescriptionStatus(p.id, "cancelled"); load(); }}>Cancel</button></td></tr>)}
    </tbody></table>
  </div>;
}
