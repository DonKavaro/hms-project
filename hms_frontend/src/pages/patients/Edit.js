import React, { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { getPatient, updatePatient } from "../../services/patients";

export default function Edit() {
  const { id } = useParams();
  const [step, setStep] = useState(1);
  const [form, setForm] = useState(null);
  const [errors, setErrors] = useState({});
  const [globalError, setGlobalError] = useState("");
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  useEffect(()=>{ (async()=>{ const r = await getPatient(id); setForm({ ...r.data, next_of_kin_input: r.data.next_of_kin?.[0] || { full_name:"", relationship:"", phone:"", phone_alt:"", email:"", address:"", is_primary:true } }); })(); }, [id]);
  if (!form) return <p>Loading...</p>;

  const submit = async () => {
    setLoading(true);
    try { await updatePatient(id, form); navigate(`/patients/${id}`); }
    catch (error) { if (error.response?.data?.errors) setErrors(error.response.data.errors); else setGlobalError(error.response?.data?.message || "Something went wrong"); }
    finally { setLoading(false); }
  };

  return <div><h2>Edit Patient: {form.patient_number}</h2>{globalError && <p>{globalError}</p>}
    {step===1 && <div><input value={form.first_name||""} onChange={(e)=>setForm({ ...form, first_name:e.target.value })} />{errors.first_name&&<small>{errors.first_name[0]}</small>}<input value={form.middle_name||""} onChange={(e)=>setForm({ ...form, middle_name:e.target.value })} /><input value={form.last_name||""} onChange={(e)=>setForm({ ...form, last_name:e.target.value })} /><input type="date" value={form.date_of_birth||""} onChange={(e)=>setForm({ ...form, date_of_birth:e.target.value })} /><select value={form.gender||""} onChange={(e)=>setForm({ ...form, gender:e.target.value })}><option value="">Gender</option><option value="male">Male</option><option value="female">Female</option><option value="other">Other</option></select></div>}
    {step===2 && <div><input value={form.phone||""} onChange={(e)=>setForm({ ...form, phone:e.target.value })} /><input value={form.phone_alt||""} onChange={(e)=>setForm({ ...form, phone_alt:e.target.value })} /><input value={form.email||""} onChange={(e)=>setForm({ ...form, email:e.target.value })} /><textarea value={form.address||""} onChange={(e)=>setForm({ ...form, address:e.target.value })} /></div>}
    {step===3 && <div><textarea value={form.allergies||""} onChange={(e)=>setForm({ ...form, allergies:e.target.value })} /><textarea value={form.chronic_conditions||""} onChange={(e)=>setForm({ ...form, chronic_conditions:e.target.value })} /><textarea value={form.current_medications||""} onChange={(e)=>setForm({ ...form, current_medications:e.target.value })} /></div>}
    {step===4 && <div><label><input type="checkbox" checked={!!form.has_insurance} onChange={(e)=>setForm({ ...form, has_insurance:e.target.checked })} /> Has Insurance</label>{form.has_insurance && <><input value={form.insurance_provider||""} onChange={(e)=>setForm({ ...form, insurance_provider:e.target.value })} /><input value={form.insurance_number||""} onChange={(e)=>setForm({ ...form, insurance_number:e.target.value })} /></>}</div>}
    <div><button disabled={step===1} onClick={()=>setStep(step-1)}>Previous</button>{step<4 ? <button onClick={()=>setStep(step+1)}>Next</button> : <button disabled={loading} onClick={submit}>{loading ? "Saving..." : "Save Changes"}</button>}</div>
  </div>;
}
