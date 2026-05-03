import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import { createPatient } from "../../services/patients";

const initial = { first_name:"", middle_name:"", last_name:"", date_of_birth:"", gender:"", blood_group:"", marital_status:"", nationality:"Tanzanian", national_id:"", patient_type:"outpatient", phone:"", phone_alt:"", email:"", address:"", city:"", region:"", country:"Tanzania", allergies:"", chronic_conditions:"", current_medications:"", past_surgeries:"", family_history:"", notes:"", has_insurance:false, insurance_provider:"", insurance_number:"", insurance_expiry:"", next_of_kin_input:{ full_name:"", relationship:"", phone:"", phone_alt:"", email:"", address:"", is_primary:true } };

export default function New() {
  const [step, setStep] = useState(1);
  const [form, setForm] = useState(initial);
  const [errors, setErrors] = useState({});
  const [globalError, setGlobalError] = useState("");
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  const validate = () => {
    const e = {};
    if (step === 1) ["first_name","last_name","date_of_birth","gender","patient_type"].forEach((f)=>{ if(!String(form[f]||"").trim()) e[f] = ["Required"]; });
    if (step === 2 && !String(form.phone||"").trim()) e.phone=["Required"];
    if (step === 4) {
      if (form.has_insurance && !String(form.insurance_provider||"").trim()) e.insurance_provider=["Required"];
      if (!String(form.next_of_kin_input.full_name||"").trim()) e.nok_full_name=["Required"];
      if (!String(form.next_of_kin_input.relationship||"").trim()) e.nok_relationship=["Required"];
      if (!String(form.next_of_kin_input.phone||"").trim()) e.nok_phone=["Required"];
    }
    setErrors(e);
    return Object.keys(e).length === 0;
  };

  const submit = async () => {
    setLoading(true);
    try {
      await createPatient(form);
      navigate("/patients");
    } catch (error) {
      if (error.response?.data?.errors) setErrors(error.response.data.errors);
      else setGlobalError(error.response?.data?.message || "Something went wrong");
    } finally { setLoading(false); }
  };

  return <div><h2>Register Patient</h2><div style={{ background:"#eee", height:8 }}><div style={{ width:`${(step/4)*100}%`, height:8, background:"#0a7" }} /></div>{globalError && <p>{globalError}</p>}
    {step===1 && <div><input placeholder="First Name" value={form.first_name} onChange={(e)=>setForm({ ...form, first_name:e.target.value.trimStart() })} />{errors.first_name&&<small>{errors.first_name[0]}</small>}
      <input placeholder="Middle Name" value={form.middle_name} onChange={(e)=>setForm({ ...form, middle_name:e.target.value.trimStart() })} />
      <input placeholder="Last Name" value={form.last_name} onChange={(e)=>setForm({ ...form, last_name:e.target.value.trimStart() })} />{errors.last_name&&<small>{errors.last_name[0]}</small>}
      <input type="date" value={form.date_of_birth} onChange={(e)=>setForm({ ...form, date_of_birth:e.target.value })} />{errors.date_of_birth&&<small>{errors.date_of_birth[0]}</small>}
      <select value={form.gender} onChange={(e)=>setForm({ ...form, gender:e.target.value })}><option value="">Gender</option><option value="male">Male</option><option value="female">Female</option><option value="other">Other</option></select>
      <select value={form.blood_group} onChange={(e)=>setForm({ ...form, blood_group:e.target.value })}><option value="">Blood Group</option><option>A+</option><option>A-</option><option>B+</option><option>B-</option><option>AB+</option><option>AB-</option><option>O+</option><option>O-</option></select>
      <select value={form.marital_status} onChange={(e)=>setForm({ ...form, marital_status:e.target.value })}><option value="">Marital Status</option><option value="single">Single</option><option value="married">Married</option><option value="divorced">Divorced</option><option value="widowed">Widowed</option></select>
      <input placeholder="Nationality" value={form.nationality} onChange={(e)=>setForm({ ...form, nationality:e.target.value.trimStart() })} />
      <input placeholder="National ID" value={form.national_id} onChange={(e)=>setForm({ ...form, national_id:e.target.value.trim() })} />
      <select value={form.patient_type} onChange={(e)=>setForm({ ...form, patient_type:e.target.value })}><option value="outpatient">Outpatient</option><option value="inpatient">Inpatient</option><option value="emergency">Emergency</option></select>
    </div>}
    {step===2 && <div><input placeholder="Phone" value={form.phone} onChange={(e)=>setForm({ ...form, phone:e.target.value.trim() })} />{errors.phone&&<small>{errors.phone[0]}</small>}<input placeholder="Alt Phone" value={form.phone_alt} onChange={(e)=>setForm({ ...form, phone_alt:e.target.value.trim() })} /><input placeholder="Email" value={form.email} onChange={(e)=>setForm({ ...form, email:e.target.value.trim() })} /><textarea placeholder="Address" value={form.address} onChange={(e)=>setForm({ ...form, address:e.target.value })} /><input placeholder="City" value={form.city} onChange={(e)=>setForm({ ...form, city:e.target.value.trimStart() })} /><input placeholder="Region" value={form.region} onChange={(e)=>setForm({ ...form, region:e.target.value.trimStart() })} /><input placeholder="Country" value={form.country} onChange={(e)=>setForm({ ...form, country:e.target.value.trimStart() })} /></div>}
    {step===3 && <div><textarea placeholder="Allergies" value={form.allergies} onChange={(e)=>setForm({ ...form, allergies:e.target.value })} /><textarea placeholder="Chronic Conditions" value={form.chronic_conditions} onChange={(e)=>setForm({ ...form, chronic_conditions:e.target.value })} /><textarea placeholder="Current Medications" value={form.current_medications} onChange={(e)=>setForm({ ...form, current_medications:e.target.value })} /><textarea placeholder="Past Surgeries" value={form.past_surgeries} onChange={(e)=>setForm({ ...form, past_surgeries:e.target.value })} /><textarea placeholder="Family History" value={form.family_history} onChange={(e)=>setForm({ ...form, family_history:e.target.value })} /><textarea placeholder="Notes" value={form.notes} onChange={(e)=>setForm({ ...form, notes:e.target.value })} /></div>}
    {step===4 && <div><label><input type="checkbox" checked={form.has_insurance} onChange={(e)=>setForm({ ...form, has_insurance:e.target.checked })} /> Has Insurance</label>
      {form.has_insurance && <><input placeholder="Insurance Provider" value={form.insurance_provider} onChange={(e)=>setForm({ ...form, insurance_provider:e.target.value.trimStart() })} />{errors.insurance_provider&&<small>{errors.insurance_provider[0]}</small>}<input placeholder="Insurance Number" value={form.insurance_number} onChange={(e)=>setForm({ ...form, insurance_number:e.target.value.trim() })} /><input type="date" value={form.insurance_expiry} onChange={(e)=>setForm({ ...form, insurance_expiry:e.target.value })} /></>}
      <h4>Next of Kin</h4><input placeholder="Full Name" value={form.next_of_kin_input.full_name} onChange={(e)=>setForm({ ...form, next_of_kin_input:{ ...form.next_of_kin_input, full_name:e.target.value.trimStart() } })} />{errors.nok_full_name&&<small>{errors.nok_full_name[0]}</small>}
      <input placeholder="Relationship" value={form.next_of_kin_input.relationship} onChange={(e)=>setForm({ ...form, next_of_kin_input:{ ...form.next_of_kin_input, relationship:e.target.value.trim() } })} />{errors.nok_relationship&&<small>{errors.nok_relationship[0]}</small>}
      <input placeholder="Phone" value={form.next_of_kin_input.phone} onChange={(e)=>setForm({ ...form, next_of_kin_input:{ ...form.next_of_kin_input, phone:e.target.value.trim() } })} />{errors.nok_phone&&<small>{errors.nok_phone[0]}</small>}
      <input placeholder="Alt Phone" value={form.next_of_kin_input.phone_alt} onChange={(e)=>setForm({ ...form, next_of_kin_input:{ ...form.next_of_kin_input, phone_alt:e.target.value.trim() } })} />
      <input placeholder="Email" value={form.next_of_kin_input.email} onChange={(e)=>setForm({ ...form, next_of_kin_input:{ ...form.next_of_kin_input, email:e.target.value.trim() } })} />
      <textarea placeholder="Address" value={form.next_of_kin_input.address} onChange={(e)=>setForm({ ...form, next_of_kin_input:{ ...form.next_of_kin_input, address:e.target.value } })} />
      <label><input type="checkbox" checked={form.next_of_kin_input.is_primary} onChange={(e)=>setForm({ ...form, next_of_kin_input:{ ...form.next_of_kin_input, is_primary:e.target.checked } })} /> Is Primary</label>
    </div>}
    <div><button disabled={step===1} onClick={()=>setStep(step-1)}>Previous</button>{step<4 ? <button onClick={()=>{ if(validate()) setStep(step+1); }}>Next</button> : <button disabled={loading} onClick={()=>{ if(validate()) submit(); }}>{loading ? "Submitting..." : "Submit"}</button>}</div>
  </div>;
}
