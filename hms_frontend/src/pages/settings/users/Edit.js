import React, { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { getUser, updateUser } from "../../../services/users";

export default function Edit() {
  const { id } = useParams();
  const [form, setForm] = useState({});
  const [errors, setErrors] = useState({});
  const [globalError, setGlobalError] = useState("");
  const navigate = useNavigate();

  useEffect(()=>{ (async()=>{ const r = await getUser(id); setForm(r.data); })(); }, [id]);

  const submit = async (e) => {
    e.preventDefault();
    try { await updateUser(id, form); navigate("/settings/users"); }
    catch (error) { if (error.response?.data?.errors) setErrors(error.response.data.errors); else setGlobalError(error.response?.data?.message || "Something went wrong"); }
  };

  return <form onSubmit={submit}><h3>Edit User</h3>{globalError && <p>{globalError}</p>}
    <input value={form.first_name||""} onChange={(e)=>setForm({...form, first_name:e.target.value.trimStart()})}/>{errors.first_name&&<small>{errors.first_name[0]}</small>}
    <input value={form.last_name||""} onChange={(e)=>setForm({...form, last_name:e.target.value.trimStart()})}/>{errors.last_name&&<small>{errors.last_name[0]}</small>}
    <input value={form.email||""} onChange={(e)=>setForm({...form, email:e.target.value.trim()})}/>{errors.email&&<small>{errors.email[0]}</small>}
    <select value={form.role||"staff"} onChange={(e)=>setForm({...form, role:e.target.value})}><option value="staff">Staff</option><option value="admin">Admin</option><option value="doctor">Doctor</option><option value="nurse">Nurse</option><option value="pharmacist">Pharmacist</option><option value="lab_tech">Lab Tech</option><option value="receptionist">Receptionist</option><option value="cashier">Cashier</option><option value="owner">Owner</option></select>
    <button type="submit">Save</button>
  </form>;
}
