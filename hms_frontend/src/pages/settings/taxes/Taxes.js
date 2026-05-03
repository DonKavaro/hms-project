import React, { useEffect, useState } from "react";
import { createTax, listTaxes } from "../../../services/settings";

export default function Taxes() {
  const [rows, setRows] = useState([]);
  const [name, setName] = useState("");
  const [rate, setRate] = useState("0.00");
  const load = async () => { const r = await listTaxes(); setRows(r.data.results || r.data); };
  useEffect(()=>{ load(); }, []);

  return <div><h3>Taxes</h3><input value={name} onChange={(e)=>setName(e.target.value.trimStart())} placeholder="Tax Name"/><input value={rate} onChange={(e)=>setRate(e.target.value)} placeholder="Rate"/><button onClick={async()=>{ await createTax({ name, rate }); setName(""); setRate("0.00"); load(); }}>Add Tax</button><ul>{rows.map((x)=><li key={x.id}>{x.name} - {x.rate}</li>)}</ul></div>;
}
