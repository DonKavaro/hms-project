import React, { useEffect, useState } from "react";
import { createDepartment, listDepartments } from "../../../services/settings";

export default function Departments() {
  const [rows, setRows] = useState([]);
  const [name, setName] = useState("");
  const [code, setCode] = useState("");

  const load = async () => { const r = await listDepartments(); setRows(r.data.results || r.data); };
  useEffect(()=>{ load(); }, []);

  return <div><h3>Departments</h3>
    <input placeholder="Name" value={name} onChange={(e)=>setName(e.target.value.trimStart())}/>
    <input placeholder="Code" value={code} onChange={(e)=>setCode(e.target.value.trim())}/>
    <button onClick={async()=>{ await createDepartment({ name, code }); setName(""); setCode(""); load(); }}>Add</button>
    <ul>{rows.map((x)=><li key={x.id}>{x.name} ({x.code})</li>)}</ul></div>;
}
