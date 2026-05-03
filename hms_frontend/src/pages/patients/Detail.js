import React, { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { addVital, getDocuments, getNextOfKin, getPatient, getTimeline, getVitals, uploadDocument } from "../../services/patients";

export default function Detail() {
  const { id } = useParams();
  const [tab, setTab] = useState("overview");
  const [patient, setPatient] = useState(null);
  const [vitals, setVitals] = useState([]);
  const [docs, setDocs] = useState([]);
  const [kin, setKin] = useState([]);
  const [timeline, setTimeline] = useState([]);
  const [globalError, setGlobalError] = useState("");
  const [showVitalModal, setShowVitalModal] = useState(false);
  const [showDocModal, setShowDocModal] = useState(false);
  const [vitalForm, setVitalForm] = useState({ temperature:"", blood_pressure_systolic:"", blood_pressure_diastolic:"", pulse_rate:"", respiratory_rate:"", oxygen_saturation:"", weight:"", height:"", notes:"" });
  const [docForm, setDocForm] = useState({ document_type:"other", title:"", file:null, notes:"" });

  const load = async () => {
    try {
      const [p, v, d, k, t] = await Promise.all([getPatient(id), getVitals(id), getDocuments(id), getNextOfKin(id), getTimeline(id)]);
      setPatient(p.data);
      setVitals(v.data.data || []);
      setDocs(d.data.data || []);
      setKin(k.data.data || []);
      setTimeline(t.data.data || []);
    } catch (error) { setGlobalError(error.response?.data?.message || "Something went wrong"); }
  };

  useEffect(()=>{ load(); }, [id]);
  if (!patient) return <p>Loading...</p>;

  return <div><h2>{patient.full_name} ({patient.patient_number})</h2>{globalError && <p>{globalError}</p>}
    <div><Link to={`/patients/${id}/edit`}>Edit Patient</Link> <button onClick={()=>setShowVitalModal(true)}>Record Vitals</button> <Link to="/appointments">Book Appointment</Link> <Link to="/wards">Admit Patient</Link> <Link to="/billing">Create Bill</Link> <button onClick={()=>window.print()}>Print Patient Card</button></div>
    <div><button onClick={()=>setTab("overview")}>Overview</button><button onClick={()=>setTab("history")}>Medical History</button><button onClick={()=>setTab("vitals")}>Vitals</button><button onClick={()=>setTab("documents")}>Documents</button><button onClick={()=>setTab("visits")}>Visit History</button></div>
    {tab==="overview" && <div><p>{patient.gender} | {patient.age} | {patient.blood_group || "-"} | {patient.patient_type}</p><p>{patient.phone}</p><p>{patient.address}</p><h4>Next of Kin</h4><ul>{kin.map((x)=><li key={x.id}>{x.full_name} - {x.relationship} - {x.phone}</li>)}</ul><h4>Insurance</h4><p>{patient.has_insurance ? `${patient.insurance_provider} (${patient.insurance_number || "-"})` : "No insurance"}</p></div>}
    {tab==="history" && <div><p>Allergies: {patient.allergies || "-"}</p><p>Chronic: {patient.chronic_conditions || "-"}</p><p>Medications: {patient.current_medications || "-"}</p><p>Surgeries: {patient.past_surgeries || "-"}</p><p>Family History: {patient.family_history || "-"}</p></div>}
    {tab==="vitals" && <div><h4>Latest</h4>{vitals[0] ? <div><p>Temp: {vitals[0].temperature}</p><p>BP: {vitals[0].blood_pressure_systolic}/{vitals[0].blood_pressure_diastolic}</p><p>Pulse: {vitals[0].pulse_rate}</p><p>Weight: {vitals[0].weight}</p><p>BMI: {vitals[0].bmi}</p></div> : <p>No vitals yet</p>}<table><thead><tr><th>Date</th><th>Temp</th><th>BP</th><th>Pulse</th><th>BMI</th></tr></thead><tbody>{vitals.map((v)=><tr key={v.id}><td>{v.recorded_at}</td><td>{v.temperature}</td><td>{v.blood_pressure_systolic}/{v.blood_pressure_diastolic}</td><td>{v.pulse_rate}</td><td>{v.bmi}</td></tr>)}</tbody></table></div>}
    {tab==="documents" && <div><button onClick={()=>setShowDocModal(true)}>Upload Document</button><ul>{docs.map((d)=><li key={d.id}>{d.title} ({d.document_type})</li>)}</ul></div>}
    {tab==="visits" && <ul>{timeline.map((e, idx)=><li key={idx}>{e.title} - {e.date}</li>)}</ul>}

    {showVitalModal && <div style={{ border:"1px solid #ccc", padding:12, marginTop:12 }}><h4>Record Vitals</h4>
      <input placeholder="Temperature" value={vitalForm.temperature} onChange={(e)=>setVitalForm({ ...vitalForm, temperature:e.target.value })} />
      <input placeholder="Systolic" value={vitalForm.blood_pressure_systolic} onChange={(e)=>setVitalForm({ ...vitalForm, blood_pressure_systolic:e.target.value })} />
      <input placeholder="Diastolic" value={vitalForm.blood_pressure_diastolic} onChange={(e)=>setVitalForm({ ...vitalForm, blood_pressure_diastolic:e.target.value })} />
      <input placeholder="Pulse" value={vitalForm.pulse_rate} onChange={(e)=>setVitalForm({ ...vitalForm, pulse_rate:e.target.value })} />
      <input placeholder="Respiratory" value={vitalForm.respiratory_rate} onChange={(e)=>setVitalForm({ ...vitalForm, respiratory_rate:e.target.value })} />
      <input placeholder="SpO2" value={vitalForm.oxygen_saturation} onChange={(e)=>setVitalForm({ ...vitalForm, oxygen_saturation:e.target.value })} />
      <input placeholder="Weight" value={vitalForm.weight} onChange={(e)=>setVitalForm({ ...vitalForm, weight:e.target.value })} />
      <input placeholder="Height" value={vitalForm.height} onChange={(e)=>setVitalForm({ ...vitalForm, height:e.target.value })} />
      <textarea placeholder="Notes" value={vitalForm.notes} onChange={(e)=>setVitalForm({ ...vitalForm, notes:e.target.value })} />
      <button onClick={async()=>{ await addVital(id, vitalForm); setShowVitalModal(false); load(); }}>Save</button>
      <button onClick={()=>setShowVitalModal(false)}>Cancel</button>
    </div>}

    {showDocModal && <div style={{ border:"1px solid #ccc", padding:12, marginTop:12 }}><h4>Upload Document</h4>
      <select value={docForm.document_type} onChange={(e)=>setDocForm({ ...docForm, document_type:e.target.value })}><option value="lab_result">Lab Result</option><option value="prescription">Prescription</option><option value="scan">Scan/X-Ray</option><option value="referral">Referral</option><option value="insurance">Insurance Card</option><option value="id_copy">ID Copy</option><option value="other">Other</option></select>
      <input placeholder="Title" value={docForm.title} onChange={(e)=>setDocForm({ ...docForm, title:e.target.value })} />
      <input type="file" onChange={(e)=>setDocForm({ ...docForm, file:e.target.files?.[0] || null })} />
      <textarea placeholder="Notes" value={docForm.notes} onChange={(e)=>setDocForm({ ...docForm, notes:e.target.value })} />
      <button onClick={async()=>{ const fd = new FormData(); fd.append("document_type", docForm.document_type); fd.append("title", docForm.title); if (docForm.file) fd.append("file", docForm.file); fd.append("notes", docForm.notes); await uploadDocument(id, fd); setShowDocModal(false); load(); }}>Upload</button>
      <button onClick={()=>setShowDocModal(false)}>Cancel</button>
    </div>}
  </div>;
}
