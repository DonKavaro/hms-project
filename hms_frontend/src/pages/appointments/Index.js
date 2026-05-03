import React, { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { callQueue, cancelAppointment, checkInAppointment, completeAppointment, confirmAppointment, getAppointments, getQueue } from "../../services/appointments";

export default function Index() {
  const [rows, setRows] = useState([]);
  const [queue, setQueue] = useState([]);
  const [filters, setFilters] = useState({ search: "", status: "", scheduled_date: "" });
  const [globalError, setGlobalError] = useState("");
  const navigate = useNavigate();

  const load = async () => {
    try {
      const [a, q] = await Promise.all([getAppointments(filters), getQueue({})]);
      setRows(a.data.results || a.data.data || []);
      setQueue(q.data.results || q.data.data || []);
    } catch (error) {
      setGlobalError(error.response?.data?.message || "Something went wrong");
    }
  };

  useEffect(() => { load(); }, []);

  return <div><h2>Appointments</h2><div><input placeholder="Search by patient/number" value={filters.search} onChange={(e)=>setFilters({ ...filters, search:e.target.value.trimStart() })} /><select value={filters.status} onChange={(e)=>setFilters({ ...filters, status:e.target.value })}><option value="">All Status</option><option value="booked">Booked</option><option value="confirmed">Confirmed</option><option value="in_queue">In Queue</option><option value="in_progress">In Progress</option><option value="completed">Completed</option><option value="cancelled">Cancelled</option></select><input type="date" value={filters.scheduled_date} onChange={(e)=>setFilters({ ...filters, scheduled_date:e.target.value })} /><button onClick={load}>Apply</button> <Link to="/appointments/new">Book Appointment</Link></div>
  {globalError && <p>{globalError}</p>}
  <table><thead><tr><th>Number</th><th>Patient</th><th>Doctor</th><th>Type</th><th>Status</th><th>Date</th><th>Time</th><th>Actions</th></tr></thead><tbody>
  {rows.length===0 ? <tr><td colSpan="8">No appointments found</td></tr> : rows.map((r)=><tr key={r.id}><td>{r.appointment_number}</td><td>{r.patient_name}</td><td>{r.doctor_name||"Unassigned"}</td><td>{r.appointment_type}</td><td>{r.status}</td><td>{r.scheduled_date}</td><td>{r.scheduled_time}</td><td>
  <button onClick={()=>navigate(`/appointments/${r.id}/edit`)}>Edit</button>
  <button onClick={async()=>{await confirmAppointment(r.id);load();}}>Confirm</button>
  <button onClick={async()=>{await checkInAppointment(r.id);load();}}>Check-In</button>
  <button onClick={async()=>{await completeAppointment(r.id);load();}}>Complete</button>
  <button onClick={async()=>{if(window.confirm("Cancel appointment?")){await cancelAppointment(r.id);load();}}}>Cancel</button>
  </td></tr>)}
  </tbody></table>

  <h3>Queue</h3>
  <table><thead><tr><th>Token</th><th>Patient</th><th>Status</th><th>Action</th></tr></thead><tbody>
  {queue.length===0 ? <tr><td colSpan="4">No queue items</td></tr> : queue.map((q)=><tr key={q.id}><td>{q.token_number}</td><td>{q.appointment}</td><td>{q.status}</td><td><button onClick={async()=>{await callQueue(q.id);load();}}>Call</button></td></tr>)}
  </tbody></table>
  </div>;
}
