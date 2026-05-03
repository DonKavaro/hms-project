import React, { useEffect, useState } from "react";
import { bulkUpdateRolePermissions, listPermissions, listRolePermissions } from "../../../services/roles";

const roles = ["owner","admin","doctor","nurse","pharmacist","lab_tech","receptionist","cashier","staff"];

export default function RolesPermissions() {
  const [permissions, setPermissions] = useState([]);
  const [selectedRole, setSelectedRole] = useState("doctor");
  const [roleMap, setRoleMap] = useState({});

  useEffect(()=>{ (async()=>{
    const p = await listPermissions();
    setPermissions(p.data.results || p.data);
  })(); }, []);

  useEffect(()=>{ (async()=>{
    const r = await listRolePermissions(selectedRole);
    const map = {};
    (r.data.data || []).forEach((x)=>{ map[x.permission_code] = x.allowed; });
    setRoleMap(map);
  })(); }, [selectedRole]);

  const save = async () => {
    const payload = permissions.map((p)=>({ code: p.code, allowed: Boolean(roleMap[p.code]) }));
    await bulkUpdateRolePermissions(selectedRole, payload);
    alert("Saved");
  };

  return <div><h3>Roles & Permissions</h3>
    <select value={selectedRole} onChange={(e)=>setSelectedRole(e.target.value)}>{roles.map((r)=><option key={r} value={r}>{r}</option>)}</select>
    <table><thead><tr><th>Category</th><th>Permission</th><th>Allowed</th></tr></thead><tbody>
      {permissions.map((p)=><tr key={p.code}><td>{p.category}</td><td>{p.name}</td><td><input type="checkbox" checked={!!roleMap[p.code]} onChange={(e)=>setRoleMap({ ...roleMap, [p.code]: e.target.checked })} /></td></tr>)}
    </tbody></table><button onClick={save}>Save Role</button></div>;
}
