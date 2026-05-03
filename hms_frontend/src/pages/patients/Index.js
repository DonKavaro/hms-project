import React, { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { deactivatePatient, getPatients } from "../../services/patients";

export default function Index() {
  const [rows, setRows] = useState([]);
  const [filters, setFilters] = useState({ search: "", gender: "", patient_type: "", is_active: "true", page: 1 });
  const [loading, setLoading] = useState(false);
  const [globalError, setGlobalError] = useState("");
  const navigate = useNavigate();

  const load = async () => {
    setLoading(true);
    try {
      const r = await getPatients(filters);
      const data = r.data.results || r.data.data || [];
      setRows(data);
    } catch (error) {
      setGlobalError(error.response?.data?.message || "Something went wrong");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { load(); }, [filters.page]);

  return <div>
    <h2>Patients</h2>
    <div><input placeholder="Search by name/phone/number" value={filters.search} onChange={(e)=>setFilters({ ...filters, search: e.target.value.trimStart() })} />
      <select value={filters.gender} onChange={(e)=>setFilters({ ...filters, gender: e.target.value })}><option value="">All Gender</option><option value="male">Male</option><option value="female">Female</option><option value="other">Other</option></select>
      <select value={filters.patient_type} onChange={(e)=>setFilters({ ...filters, patient_type: e.target.value })}><option value="">All Type</option><option value="outpatient">Outpatient</option><option value="inpatient">Inpatient</option><option value="emergency">Emergency</option></select>
      <select value={filters.is_active} onChange={(e)=>setFilters({ ...filters, is_active: e.target.value })}><option value="">All Status</option><option value="true">Active</option><option value="false">Inactive</option></select>
      <button onClick={()=>setFilters({ ...filters, page: 1 }) || load()}>Apply</button>
      <Link to="/patients/new">Register Patient</Link>
    </div>
    {globalError && <p>{globalError}</p>}
    {loading ? <p>Loading...</p> : <table><thead><tr><th>Patient Number</th><th>Full Name</th><th>Age / Gender</th><th>Phone</th><th>Patient Type</th><th>Blood Group</th><th>Insurance</th><th>Status</th><th>Actions</th></tr></thead><tbody>
      {rows.length === 0 ? <tr><td colSpan="9">No patients found</td></tr> : rows.map((p)=><tr key={p.id} onClick={()=>navigate(`/patients/${p.id}`)} style={{ cursor: "pointer" }}>
        <td>{p.patient_number}</td><td>{p.full_name}</td><td>{p.age} / {p.gender}</td><td>{p.phone}</td><td>{p.patient_type}</td><td>{p.blood_group || "-"}</td><td>{p.has_insurance ? "Yes" : "No"}</td><td>{p.is_active ? "Active" : "Inactive"}</td>
        <td><button onClick={(e)=>{e.stopPropagation();navigate(`/patients/${p.id}`);}}>View</button><button onClick={(e)=>{e.stopPropagation();navigate(`/patients/${p.id}/edit`);}}>Edit</button><button onClick={async(e)=>{e.stopPropagation(); if(window.confirm("Deactivate patient?")){ await deactivatePatient(p.id); load(); }}}>Deactivate</button></td>
      </tr>)}
    </tbody></table>}
    <div><button disabled={filters.page<=1} onClick={()=>setFilters({ ...filters, page: filters.page-1 })}>Prev</button><span> Page {filters.page} </span><button onClick={()=>setFilters({ ...filters, page: filters.page+1 })}>Next</button></div>
  </div>;
}
