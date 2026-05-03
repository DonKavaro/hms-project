import React, { useEffect, useState } from "react";
import { createPaymentMethod, listPaymentMethods } from "../../../services/settings";

export default function PaymentMethods() {
  const [rows, setRows] = useState([]);
  const [name, setName] = useState("");
  const load = async () => { const r = await listPaymentMethods(); setRows(r.data.results || r.data); };
  useEffect(()=>{ load(); }, []);

  return <div><h3>Payment Methods</h3><input value={name} onChange={(e)=>setName(e.target.value.trimStart())} placeholder="Name"/><button onClick={async()=>{ await createPaymentMethod({ name }); setName(""); load(); }}>Add Method</button><ul>{rows.map((x)=><li key={x.id}>{x.name}</li>)}</ul></div>;
}
