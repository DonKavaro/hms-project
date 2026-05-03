import React, { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { getUser, resetUserPassword } from "../../../services/users";

export default function Detail() {
  const { id } = useParams();
  const [user, setUser] = useState(null);
  const [globalError, setGlobalError] = useState("");

  useEffect(()=>{ (async()=>{ const r = await getUser(id); setUser(r.data); })(); }, [id]);

  return <div><h3>User Detail</h3>{globalError && <p>{globalError}</p>}{!user ? <p>Loading...</p> : <div>
    <p>{user.first_name} {user.last_name}</p><p>{user.email}</p><p>{user.role}</p>
    <button onClick={async()=>{ try { await resetUserPassword(id, "TempPass123!"); setGlobalError("Password reset to TempPass123!"); } catch(e){ setGlobalError(e.response?.data?.message || "Something went wrong"); } }}>Reset Password</button>
  </div>}</div>;
}
