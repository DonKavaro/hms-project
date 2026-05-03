import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import { createUser } from "../../../services/users";

export default function New() {
  const [form, setForm] = useState({ role: "staff" });
  const [errors, setErrors] = useState({});
  const [globalError, setGlobalError] = useState("");
  const navigate = useNavigate();

  const submit = async (e) => {
    e.preventDefault();
    const localErrors = {};
    ["first_name", "last_name", "username", "email", "password"].forEach((f)=>{ if(!String(form[f]||"").trim()) localErrors[f]=["Required"]; });
    if (Object.keys(localErrors).length) { setErrors(localErrors); return; }
    try { await createUser(form); navigate("/settings/users"); }
    catch (error) { if (error.response?.data?.errors) setErrors(error.response.data.errors); else setGlobalError(error.response?.data?.message || "Something went wrong"); }
  };

  return <form onSubmit={submit}><h3>New User</h3>{globalError && <p>{globalError}</p>}
    <input placeholder="First Name" onChange={(e)=>setForm({...form, first_name:e.target.value.trimStart()})}/>{errors.first_name&&<small>{errors.first_name[0]}</small>}
    <input placeholder="Last Name" onChange={(e)=>setForm({...form, last_name:e.target.value.trimStart()})}/>{errors.last_name&&<small>{errors.last_name[0]}</small>}
    <input placeholder="Username" onChange={(e)=>setForm({...form, username:e.target.value.trim()})}/>{errors.username&&<small>{errors.username[0]}</small>}
    <input placeholder="Email" onChange={(e)=>setForm({...form, email:e.target.value.trim()})}/>{errors.email&&<small>{errors.email[0]}</small>}
    <input type="password" placeholder="Password" onChange={(e)=>setForm({...form, password:e.target.value})}/>{errors.password&&<small>{errors.password[0]}</small>}
    <select value={form.role} onChange={(e)=>setForm({...form, role:e.target.value})}><option value="staff">Staff</option><option value="admin">Admin</option><option value="doctor">Doctor</option><option value="nurse">Nurse</option><option value="pharmacist">Pharmacist</option><option value="lab_tech">Lab Tech</option><option value="receptionist">Receptionist</option><option value="cashier">Cashier</option><option value="owner">Owner</option></select>
    <button type="submit">Create</button>
  </form>;
}
