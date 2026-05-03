import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { deactivateUser, listUsers, toggleUserStatus } from "../../../services/users";

export default function Index() {
  const [rows, setRows] = useState([]);
  const [globalError, setGlobalError] = useState("");

  const load = async () => {
    const r = await listUsers();
    setRows(r.data.results || r.data);
  };

  useEffect(() => { load(); }, []);

  return <div><h3>Users</h3><Link to="/settings/users/new">New User</Link>{globalError && <p>{globalError}</p>}<table><thead><tr><th>Name</th><th>Role</th><th>Status</th><th>Last Login</th><th>Actions</th></tr></thead><tbody>
    {rows.length === 0 ? <tr><td colSpan="5">No users found</td></tr> : rows.map((u) => <tr key={u.id}><td>{u.first_name} {u.last_name}</td><td>{u.role}</td><td>{u.is_active ? "Active" : "Inactive"}</td><td>{u.last_login || "Never"}</td><td>
      <Link to={`/settings/users/${u.id}`}>Detail</Link> <Link to={`/settings/users/${u.id}/edit`}>Edit</Link>
      <button onClick={async()=>{ if(window.confirm("Deactivate user?")){ try { await deactivateUser(u.id); load(); } catch(e){ setGlobalError(e.response?.data?.message||"Something went wrong"); }}}}>Delete</button>
      <button onClick={async()=>{ try { await toggleUserStatus(u.id); load(); } catch(e){ setGlobalError(e.response?.data?.message||"Something went wrong"); }}}>Toggle</button>
    </td></tr>)}
  </tbody></table></div>;
}
