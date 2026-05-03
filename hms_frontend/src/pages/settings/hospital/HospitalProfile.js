import React, { useEffect, useState } from "react";
import { getHospitalProfile, updateHospitalProfile } from "../../../services/hospital";

export default function HospitalProfile() {
  const [form, setForm] = useState({});
  const [errors, setErrors] = useState({});
  const [globalError, setGlobalError] = useState("");

  useEffect(() => { (async () => {
    const r = await getHospitalProfile();
    setForm(r.data.data);
  })(); }, []);

  const onSubmit = async (e) => {
    e.preventDefault();
    try {
      await updateHospitalProfile(form);
      setGlobalError("Saved successfully");
    } catch (error) {
      if (error.response?.data?.errors) setErrors(error.response.data.errors);
      else setGlobalError(error.response?.data?.message || "Something went wrong");
    }
  };

  return <form onSubmit={onSubmit}><h3>Hospital Profile</h3>{globalError && <p>{globalError}</p>}
    <input placeholder="Name" value={form.name || ""} onChange={(e) => setForm({ ...form, name: e.target.value.trimStart() })} />{errors.name && <small>{errors.name[0]}</small>}
    <input placeholder="Email" value={form.email || ""} onChange={(e) => setForm({ ...form, email: e.target.value.trim() })} />
    <input placeholder="Phone" value={form.phone || ""} onChange={(e) => setForm({ ...form, phone: e.target.value.trim() })} />
    <input placeholder="Registration Number" value={form.registration_number || ""} onChange={(e) => setForm({ ...form, registration_number: e.target.value.trim() })} />
    <select value={form.hospital_type || "private"} onChange={(e) => setForm({ ...form, hospital_type: e.target.value })}>
      <option value="government">Government</option><option value="private">Private</option><option value="mission">Mission</option><option value="clinic">Clinic</option>
    </select>
    <button type="submit">Save</button>
  </form>;
}
